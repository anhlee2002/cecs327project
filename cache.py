import os
import time


class QueryCache:
    def __init__(self, ttl_seconds=None):
        if ttl_seconds is None:
            ttl_seconds = float(os.environ.get("CACHE_TTL_SECONDS", "60"))
        self.ttl = ttl_seconds
        self._store = {}     
        self.hits = 0
        self.misses = 0

    def get(self, key):
        entry = self._store.get(key)
        if entry is not None:
            stored_at, answer = entry
            age = time.monotonic() - stored_at
            if age <= self.ttl:
                self.hits += 1
                return answer, age
            del self._store[key]  # expired
        self.misses += 1
        return None

    def put(self, key, answer):
        if self.ttl > 0:
            self._store[key] = (time.monotonic(), answer)

    def clear(self):
        self._store.clear()

    def stats(self):
        return f"cache: {self.hits} hits, {self.misses} misses, {len(self._store)} entries"