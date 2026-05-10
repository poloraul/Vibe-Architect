from __future__ import annotations
"""Configuration storage."""

from pathlib import Path
from typing import Any

import yaml

from vibe_architect.utils import get_config_path


class ConfigStore:
    """Manage application configuration storage."""

    def __init__(self, config_path: Path | None = None):
        """Initialize config store."""
        self.config_path = config_path or get_config_path()
        self._config: dict[str, Any] = {}
        self._load()

    def _load(self) -> None:
        """Load configuration from file."""
        if self.config_path.exists():
            with open(self.config_path) as f:
                self._config = yaml.safe_load(f) or {}
        else:
            self._config = {}

    def _save(self) -> None:
        """Save configuration to file."""
        self.config_path.parent.mkdir(parents=True, exist_ok=True)
        with open(self.config_path, "w") as f:
            yaml.dump(self._config, f, default_flow_style=False)

    def get(self, key: str, default: Any = None) -> Any:
        """Get configuration value."""
        keys = key.split(".")
        value = self._config
        for k in keys:
            if isinstance(value, dict):
                value = value.get(k)
            else:
                return default
            if value is None:
                return default
        return value

    def set(self, key: str, value: Any) -> None:
        """Set configuration value."""
        keys = key.split(".")
        config = self._config
        for k in keys[:-1]:
            if k not in config:
                config[k] = {}
            config = config[k]
        config[keys[-1]] = value
        self._save()

    def delete(self, key: str) -> None:
        """Delete configuration value."""
        keys = key.split(".")
        config = self._config
        for k in keys[:-1]:
            if k not in config:
                return
            config = config[k]
        if keys[-1] in config:
            del config[keys[-1]]
            self._save()

    def get_all(self) -> dict[str, Any]:
        """Get all configuration."""
        return self._config.copy()

    def clear(self) -> None:
        """Clear all configuration."""
        self._config = {}
        self._save()
