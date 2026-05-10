from __future__ import annotations
"""Utility helper functions."""

import os
from datetime import datetime
from pathlib import Path
from typing import Any


def get_home_dir() -> Path:
    """Get the vibe-architect home directory."""
    home = Path.home() / ".vibe-architect"
    home.mkdir(parents=True, exist_ok=True)
    return home


def get_conversations_dir() -> Path:
    """Get the conversations storage directory."""
    path = get_home_dir() / "conversations"
    path.mkdir(parents=True, exist_ok=True)
    return path


def get_solutions_dir() -> Path:
    """Get the solutions storage directory."""
    path = get_home_dir() / "solutions"
    path.mkdir(parents=True, exist_ok=True)
    return path


def get_cache_dir() -> Path:
    """Get the cache directory."""
    path = get_home_dir() / "cache"
    path.mkdir(parents=True, exist_ok=True)
    return path


def get_config_path() -> Path:
    """Get the config file path."""
    return get_home_dir() / "config.yaml"


def generate_id(prefix: str = "") -> str:
    """Generate a unique ID with optional prefix."""
    timestamp = datetime.now().strftime("%Y%m%d-%H%M%S")
    return f"{prefix}-{timestamp}" if prefix else timestamp


def ensure_dir(path: Path) -> Path:
    """Ensure a directory exists."""
    path.mkdir(parents=True, exist_ok=True)
    return path


def truncate_text(text: str, max_length: int = 100) -> str:
    """Truncate text to max length with ellipsis."""
    if len(text) <= max_length:
        return text
    return text[: max_length - 3] + "..."


def format_datetime(dt: datetime) -> str:
    """Format datetime for display."""
    return dt.strftime("%Y-%m-%d %H:%M:%S")


def safe_get(d: dict[str, Any], *keys: str, default: Any = None) -> Any:
    """Safely get nested dictionary value."""
    for key in keys:
        if not isinstance(d, dict):
            return default
        d = d.get(key, default)
        if d is None:
            return default
    return d


def load_env_file(path: Path | str | None = None) -> None:
    """Load environment variables from .env file."""
    from dotenv import load_dotenv

    if path:
        load_dotenv(path)
    else:
        # Try to load from current directory or home
        env_path = Path(".env")
        if env_path.exists():
            load_dotenv(env_path)
