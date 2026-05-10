from __future__ import annotations
"""Temporary cache storage."""

import json
import time
from pathlib import Path
from typing import Any

from vibe_architect.utils import get_cache_dir


class Cache:
    """Simple file-based cache with TTL support."""

    def __init__(self, cache_dir: Path | None = None, default_ttl: int = 3600):
        """Initialize cache.

        Args:
            cache_dir: Directory for cache files
            default_ttl: Default time-to-live in seconds (default: 1 hour)
        """
        self.cache_dir = cache_dir or get_cache_dir()
        self.cache_dir.mkdir(parents=True, exist_ok=True)
        self.default_ttl = default_ttl

    def _get_cache_path(self, key: str) -> Path:
        """Get cache file path for a key."""
        # Sanitize key for use as filename
        safe_key = "".join(c if c.isalnum() or c in "-_" else "_" for c in key)
        return self.cache_dir / f"{safe_key}.json"

    def get(self, key: str) -> Any | None:
        """Get value from cache.

        Args:
            key: Cache key

        Returns:
            Cached value or None if expired/not found
        """
        cache_path = self._get_cache_path(key)
        if not cache_path.exists():
            return None

        try:
            with open(cache_path) as f:
                data = json.load(f)

            # Check expiration
            if data.get("expires_at") and time.time() > data["expires_at"]:
                cache_path.unlink()
                return None

            return data.get("value")
        except (json.JSONDecodeError, KeyError):
            return None

    def set(self, key: str, value: Any, ttl: int | None = None) -> None:
        """Set value in cache.

        Args:
            key: Cache key
            value: Value to cache
            ttl: Time-to-live in seconds (default: default_ttl)
        """
        cache_path = self._get_cache_path(key)
        ttl = ttl if ttl is not None else self.default_ttl

        data = {
            "value": value,
            "created_at": time.time(),
            "expires_at": time.time() + ttl if ttl > 0 else None,
        }

        with open(cache_path, "w") as f:
            json.dump(data, f)

    def delete(self, key: str) -> bool:
        """Delete value from cache.

        Args:
            key: Cache key

        Returns:
            True if deleted, False if not found
        """
        cache_path = self._get_cache_path(key)
        if cache_path.exists():
            cache_path.unlink()
            return True
        return False

    def clear(self) -> int:
        """Clear all cache entries.

        Returns:
            Number of entries cleared
        """
        count = 0
        for cache_file in self.cache_dir.glob("*.json"):
            cache_file.unlink()
            count += 1
        return count

    def cleanup_expired(self) -> int:
        """Remove expired cache entries.

        Returns:
            Number of entries removed
        """
        count = 0
        for cache_file in self.cache_dir.glob("*.json"):
            try:
                with open(cache_file) as f:
                    data = json.load(f)
                if data.get("expires_at") and time.time() > data["expires_at"]:
                    cache_file.unlink()
                    count += 1
            except (json.JSONDecodeError, KeyError):
                cache_file.unlink()
                count += 1
        return count

    def get_stats(self) -> dict[str, Any]:
        """Get cache statistics."""
        total = 0
        expired = 0
        total_size = 0

        for cache_file in self.cache_dir.glob("*.json"):
            total += 1
            total_size += cache_file.stat().st_size
            try:
                with open(cache_file) as f:
                    data = json.load(f)
                if data.get("expires_at") and time.time() > data["expires_at"]:
                    expired += 1
            except (json.JSONDecodeError, KeyError):
                expired += 1

        return {
            "total_entries": total,
            "expired_entries": expired,
            "total_size_bytes": total_size,
            "cache_dir": str(self.cache_dir),
        }
