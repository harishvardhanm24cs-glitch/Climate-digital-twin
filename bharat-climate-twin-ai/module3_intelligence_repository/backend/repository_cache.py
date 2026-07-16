import time
from typing import Dict, Any, Optional

class RepositoryCache:
    """
    Repository Cache (Module 3 – Phase 3.5).
    In-memory caching layer storing serializable snapshots.
    """

    def __init__(self):
        self._cache: Dict[str, Dict[str, Any]] = {}

    def get(self, key: str) -> Optional[Any]:
        """Retrieve value from cache if present and not expired."""
        if key not in self._cache:
            return None
        
        entry = self._cache[key]
        if time.time() > entry["expires_at"]:
            del self._cache[key]
            return None
            
        return entry["value"]

    def set(self, key: str, value: Any, ttl_seconds: int = 300) -> None:
        """Store value in cache with a specific TTL."""
        self._cache[key] = {
            "value": value,
            "expires_at": time.time() + ttl_seconds
        }

    def invalidate(self, key: str) -> None:
        if key in self._cache:
            del self._cache[key]

    def clear(self) -> None:
        self._cache.clear()

    def get_status(self) -> Dict[str, Any]:
        """Return cache health status and footprint statistics."""
        active_keys = []
        now = time.time()
        for k, entry in self._cache.items():
            if now <= entry["expires_at"]:
                active_keys.append(k)

        return {
            "cache_size": len(active_keys),
            "cached_keys": active_keys,
            "status": "HEALTHY"
        }
