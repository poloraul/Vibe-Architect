from __future__ import annotations
"""Provider factory for creating LLM provider instances."""

from typing import Any

from vibe_architect.provider.anthropic_provider import AnthropicProvider
from vibe_architect.provider.base import BaseProvider, ProviderType
from vibe_architect.provider.config import ProviderConfig
from vibe_architect.provider.openai_provider import OpenAIProvider
from vibe_architect.provider.openrouter_provider import OpenRouterProvider


class ProviderFactory:
    """Factory for creating LLM provider instances."""

    _providers: dict[ProviderType, type[BaseProvider]] = {
        ProviderType.OPENAI: OpenAIProvider,
        ProviderType.ANTHROPIC: AnthropicProvider,
        ProviderType.OPENROUTER: OpenRouterProvider,
    }

    def __init__(self, config: ProviderConfig | None = None):
        """Initialize factory with optional config."""
        self.config = config or ProviderConfig()

    @classmethod
    def register_provider(cls, provider_type: ProviderType, provider_class: type[BaseProvider]) -> None:
        """Register a new provider type."""
        cls._providers[provider_type] = provider_class

    @classmethod
    def get_available_providers(cls) -> list[ProviderType]:
        """Get list of available provider types."""
        return list(cls._providers.keys())

    def create(
        self,
        provider_type: ProviderType | None = None,
        api_key: str | None = None,
        model: str | None = None,
        **kwargs: Any,
    ) -> BaseProvider:
        """Create a provider instance.

        Args:
            provider_type: Provider to use (defaults to configured default)
            api_key: API key (defaults to configured key)
            model: Default model to use
            **kwargs: Additional provider-specific options

        Returns:
            Configured provider instance

        Raises:
            ValueError: If provider type is invalid or API key not configured
        """
        # Determine provider type
        if provider_type is None:
            provider_type = self.config.get_default_provider()
            if provider_type is None:
                # Fall back to first configured provider
                configured = self.config.get_all_configured_providers()
                if configured:
                    provider_type = configured[0]
                else:
                    raise ValueError(
                        "No provider configured. Please set API key using 'vibe config' command."
                    )

        # Validate provider type
        if provider_type not in self._providers:
            raise ValueError(
                f"Unknown provider type: {provider_type}. "
                f"Available: {list(self._providers.keys())}"
            )

        # Get API key
        final_api_key = api_key or self.config.get_api_key(provider_type)
        if not final_api_key:
            raise ValueError(
                f"API key not configured for {provider_type.value}. "
                f"Please set it using 'vibe config' command or {provider_type.value.upper()}_API_KEY "
                "environment variable."
            )

        # Get default model
        final_model = model or self.config.get_default_model(provider_type)

        # Get base URL (for custom endpoints like Baidu Qianfan)
        base_url = self.config.get_base_url(provider_type)
        if base_url:
            kwargs.setdefault("base_url", base_url)

        # Create provider instance
        provider_class = self._providers[provider_type]
        return provider_class(api_key=final_api_key, default_model=final_model, **kwargs)

    def create_default(self, **kwargs: Any) -> BaseProvider:
        """Create the default configured provider."""
        return self.create(**kwargs)
