import os
from datetime import datetime, timedelta, timezone
from heapq import merge
from zoneinfo import ZoneInfo

import db
import devices as cfg

PST = ZoneInfo("America/Los_Angeles")   # results are shown in Pacific time
UTC = timezone.utc
FAR_FUTURE = datetime(9999, 1, 1, tzinfo=UTC)

def sensors(role, house=None):
    return [s for s in cfg.SENSORS
            if s["role"] == role
            and (house is None or s["house"] == house)
            and not s["sensor_uid"].startswith("REPLACE")]


def house_of(sensor_uid):
    for s in cfg.SENSORS:
        if s["sensor_uid"] == sensor_uid:
            return s["house"]
    return "?"


def now_utc():
    override = os.environ.get("NOW_OVERRIDE")
    if override:
        dt = datetime.fromisoformat(override)
        return dt if dt.tzinfo else dt.replace(tzinfo=UTC)
    return datetime.now(UTC)


def fmt(dt):
    return dt.astimezone(PST).strftime("%Y-%m-%d %I:%M %p %Z")


def share_start():
    env = os.environ.get("SHARE_START")
    if env:
        dt = datetime.fromisoformat(env)
        return dt if dt.tzinfo else dt.replace(tzinfo=UTC)
    peer_ids = [s["sensor_uid"] for s in sensors_all_roles(cfg.PEER_HOUSE)]
    return db.first_timestamp("local", peer_ids) or FAR_FUTURE


def sensors_all_roles(house):
    return [s for s in cfg.SENSORS if s["house"] == house and not s["sensor_uid"].startswith("REPLACE")]

def get_rows(role, start, end, sh_start):
    all_targets = [(s["sensor_uid"], s["column_match"]) for s in sensors(role)]
    peer_targets = [(s["sensor_uid"], s["column_match"]) for s in sensors(role, cfg.PEER_HOUSE)]

    streams = [db.fetch("local", all_targets, start, end)]
    notes = []
    if peer_targets and start < sh_start:
        peer_end = min(end, sh_start)
        streams.append(db.fetch("peer", peer_targets, start, peer_end))
        notes.append(f"window starts before sharing began ({fmt(sh_start) if sh_start != FAR_FUTURE else 'not shared yet'}); "
                     f"teammate data before that point was fetched from the teammate's database")
    else:
        notes.append("window fully covered by the local database")

    rows, seen = [], set()
    for ts, sensor_uid, value in merge(*streams, key=lambda r: r[0]):
        key = (sensor_uid, ts)
        if key in seen:
            continue
        seen.add(key)
        rows.append((ts, house_of(sensor_uid), sensor_uid, float(value)))
    return rows, notes


def _by_house(rows):
    out = {}
    for _, house, _, value in rows:
        out.setdefault(house, []).append(value)
    return out


WINDOWS = [("past hour", timedelta(hours=1)),
           ("past week", timedelta(days=7)),
           ("past month", timedelta(days=30))]


def q_fridge_moisture():
    end = now_utc()
    sh = share_start()
    lines = ["Average fridge moisture (percent):"]
    for label, span in WINDOWS:
        rows, notes = get_rows("fridge_moisture", end - span, end, sh)
        by_house = _by_house(rows)
        if not rows:
            lines.append(f"  {label}: no data")
            continue
        parts = [f"House {h}: {sum(v)/len(v):.2f}% (n={len(v)})" for h, v in sorted(by_house.items())]
        allv = [r[3] for r in rows]
        lines.append(f"  {label}: combined {sum(allv)/len(allv):.2f}% | " + " | ".join(parts))
        lines.append(f"      [{notes[0]}]")
    lines.append(f"(as of {fmt(end)})")
    return "\n".join(lines)

def find_cycles(rows):
    gap = timedelta(minutes=cfg.WATER_CYCLE_MAX_GAP_MIN)
    cycles, cur, last_ts = [], [], None
    for ts, v in rows:
        if v >= cfg.WATER_CYCLE_THRESHOLD:
            if cur and last_ts is not None and ts - last_ts > gap:
                cycles.append(cur)
                cur = []
            cur.append(v)
            last_ts = ts
        elif cur:
            cycles.append(cur)
            cur = []
    if cur:
        cycles.append(cur)
    return [max(c) * cfg.WATER_TO_GALLONS for c in cycles]


def q_dishwasher_water():
    end = now_utc()
    sh = share_start()
    lines = ["Average water per dishwasher cycle (gallons):"]
    for label, span in WINDOWS:
        rows, notes = get_rows("dishwasher_water", end - span, end, sh)
        per_house = {}
        for ts, house, sensor_uid, value in rows:
            per_house.setdefault((house, sensor_uid), []).append((ts, value))
        results, all_cycles = [], []
        for (house, _), series in sorted(per_house.items()):
            cycles = find_cycles(series)
            all_cycles += cycles
            if cycles:
                results.append(f"House {house}: {sum(cycles)/len(cycles):.3f} gal ({len(cycles)} cycles)")
        if not all_cycles:
            lines.append(f"  {label}: no cycles found")
            continue
        lines.append(f"  {label}: combined {sum(all_cycles)/len(all_cycles):.3f} gal | " + " | ".join(results))
        lines.append(f"      [{notes[0]}]")
    lines.append(f"(as of {fmt(end)})")
    return "\n".join(lines)

def energy_kwh(values, span):
    if not values:
        return 0.0
    if cfg.ELECTRICITY_UNIT == "kwh":
        return sum(values)
    mean = sum(values) / len(values)
    watts = mean * cfg.MAINS_VOLTS if cfg.ELECTRICITY_UNIT == "amps" else mean
    return watts * (span.total_seconds() / 3600) / 1000


def q_electricity():
    end = now_utc()
    span = timedelta(hours=24)
    rows, notes = get_rows("electricity", end - span, end, share_start())

    # house -> sensor -> readings. Energy is computed PER SENSOR, then summed per
    # house (a house has several meters: fridge, second fridge, dishwasher).
    per = {}
    for _, house, sensor_uid, value in rows:
        per.setdefault(house, {}).setdefault(sensor_uid, []).append(value)
    totals = {h: sum(energy_kwh(v, span) for v in sensors_.values()) for h, sensors_ in per.items()}
    counts = {h: sum(len(v) for v in sensors_.values()) for h, sensors_ in per.items()}

    if len(totals) < 2:
        missing = {cfg.MY_HOUSE, cfg.PEER_HOUSE} - set(totals)
        return f"Not enough data to compare houses (no electricity data for house {', '.join(sorted(missing))})."
    (h1, e1), (h2, e2) = sorted(totals.items(), key=lambda kv: kv[1], reverse=True)
    diff = e1 - e2
    pct = (diff / e2 * 100) if e2 else float("inf")
    lines = [f"Electricity, {fmt(end - span)} to {fmt(end)}:"]
    for h in sorted(totals):
        lines.append(f"  House {h}: {totals[h]:.2f} kWh ({len(per[h])} meters, {counts[h]} readings)")
    lines.append(f"House {h1} consumed more: +{diff:.2f} kWh ({pct:.1f}% higher than House {h2}).")
    if pct > 25:
        lines.append(f"Note: House {h1} looks unusually high (>25% above the other house).")
    low, high = sorted(counts.values())
    if high and low / high < 0.8:
        lines.append("Warning: the houses have very different reading counts "
                     "(one house may have stopped sending data), so this comparison may be skewed.")
    lines.append(f"[{notes[0]}]")
    return "\n".join(lines)


HANDLERS = [q_fridge_moisture, q_dishwasher_water, q_electricity]