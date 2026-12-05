import os
from contextlib import closing

import psycopg2

TABLE = "sensor_readings"


def _url(name):
    url = os.environ.get(name)
    if not url:
        raise RuntimeError(f"Environment variable {name} is not set.")
    return url


def fetch(which, targets, start, end):
    if not targets:
        return []
    url = _url("postgresql://neondb_owner:npg_yOqnw3SLoIp8@ep-cold-forest-begr0kj8-pooler.c-9.us-east-2.aws.neon.tech/neondb?sslmode=require&channel_binding=require" if which == "local" else "postgresql://neondb_owner:npg_0fApkyQGY1PN@ep-curly-forest-bf6vll1s.c-5.us-west-2.aws.neon.tech/neondb?sslmode=require&channel_binding=require")
    cond = " OR ".join(["(sensor_uid = %s AND sensor_column ILIKE %s)"] * len(targets))
    params = [p for t in targets for p in t] + [start, end]
    sql = (f"SELECT reading_time, sensor_uid, reading FROM {TABLE} "
           f"WHERE ({cond}) AND reading_time >= %s AND reading_time < %s "
           "ORDER BY reading_time")
    with closing(psycopg2.connect(url)) as conn, conn.cursor() as cur:
        cur.execute(sql, params)
        return cur.fetchall()


def first_timestamp(which, sensor_uids):
    if not sensor_uids:
        return None
    url = _url("postgresql://neondb_owner:npg_yOqnw3SLoIp8@ep-cold-forest-begr0kj8-pooler.c-9.us-east-2.aws.neon.tech/neondb?sslmode=require&channel_binding=require" if which == "local" else "postgresql://neondb_owner:npg_0fApkyQGY1PN@ep-curly-forest-bf6vll1s.c-5.us-west-2.aws.neon.tech/neondb?sslmode=require&channel_binding=require")
    sql = f"SELECT MIN(reading_time) FROM {TABLE} WHERE sensor_uid = ANY(%s)"
    with closing(psycopg2.connect(url)) as conn, conn.cursor() as cur:
        cur.execute(sql, (list(sensor_uids),))
        return cur.fetchone()[0]