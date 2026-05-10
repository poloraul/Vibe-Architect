from __future__ import annotations
"""Provider configuration management."""

import os
from pathlib import Path
from typing import Any

import yaml

from vibe_architect.provider.base import ProviderType
from vibe_architect.utils import get_config_path, get_home_dir, load_env_file


class ProviderConfig:
    """Manage provider configuration."""

    def __init__(self, config_path: Path | None = None):
        """Initialize configuration manager."""
        load_env_file()
        self.config_path = config_path or get_config_path()
        self._config: dict[str, Any] = {}
        self._load_config()

    def _load_config(self) -> None:
        """Load configuration from file."""
        if self.config_path.exists():
            with open(self.config_path) as f:
                self._config = yaml.safe_load(f) or {}
        else:
            self._config = {"providers": {}}

    def _save_config(self) -> None:
        """Save configuration to file."""
        self.config_path.parent.mkdir(parents=True, exist_ok=True)
        with open(self.config_path, "w") as f:
            yaml.dump(self._config, f, default_flow_style=False)

    def get_api_key(self, provider: ProviderType) -> str | None:
        """Get API key for a provider.

        Priority: environment variable > config file
        """
        # Try environment variable first
        env_key = f"{provider.value.upper()}_API_KEY"
        if os.getenv(env_key):
            return os.getenv(env_key)

        # Fall back to config file
        return self._config.get("providers", {}).get(provider.value, {}).get("api_key")

    def set_api_key(self, provider: ProviderType, api_key: str) -> None:
        """Set API key for a provider in config file."""
        if "providers" not in self._config:
            self._config["providers"] = {}
        if provider.value not in self._config["providers"]:
            self._config["providers"][provider.value] = {}
        self._config["providers"][provider.value]["api_key"] = api_key
        self._save_config()

    def get_default_model(self, provider: ProviderType) -> str | None:
        """Get default model for a provider."""
        # Try environment variable first
        env_key = f"{provider.value.upper()}_DEFAULT_MODEL"
        if os.getenv(env_key):
            return os.getenv(env_key)

        # Fall back to config file
        return self._config.get("providers", {}).get(provider.value, {}).get("default_model")

    def set_default_model(self, provider: ProviderType, model: str) -> None:
        """Set default model for a provider."""
        if "providers" not in self._config:
            self._config["providers"] = {}
        if provider.value not in self._config["providers"]:
            self._config["providers"][provider.value] = {}
        self._config["providers"][provider.value]["default_model"] = model
        self._save_config()

    def get_default_provider(self) -> ProviderType | None:
        """Get the default provider."""
        # Try environment variable
        if os.getenv("DEFAULT_PROVIDER"):
            try:
                return ProviderType(os.getenv("DEFAULT_PROVIDER", "").lower())
            except ValueError:
                pass

        # Fall back to config
        provider_str = self._config.get("default_provider")
        if provider_str:
            try:
                return ProviderType(provider_str)
            except ValueError:
                pass

        return None

    def set_default_provider(self, provider: ProviderType) -> None:
        """Set the default provider."""
        self._config["default_provider"] = provider.value
        self._save_config()

    def get_all_configured_providers(self) -> list[ProviderType]:
        """Get list of providers that have API keys configured."""
        configured = []
        for provider in ProviderType:
            if self.get_api_key(provider):
                configured.append(provider)
        return configured

    def is_configured(self, provider: ProviderType) -> bool:
        """Check if a provider has API key configured."""
        return bool(self.get_api_key(provider))

    def get_base_url(self, provider: ProviderType) -> str | None:
        """Get base URL for a provider.

        Priority: config file > environment variable
        Config file takes precedence so explicit user settings are not overridden.
        """
        # Config file first
        config_url = self._config.get("providers", {}).get(provider.value, {}).get("base_url")
        if config_url:
            return config_url

        # Fall back to environment variable
        env_key = f"{provider.value.upper()}_BASE_URL"
        if os.getenv(env_key):
            return os.getenv(env_key)

        return None

    def set_base_url(self, provider: ProviderType, base_url: str) -> None:
        """Set base URL for a provider."""
        if "providers" not in self._config:
            self._config["providers"] = {}
        if provider.value not in self._config["providers"]:
            self._config["providers"][provider.value] = {}
        self._config["providers"][provider.value]["base_url"] = base_url
        self._save_config()
