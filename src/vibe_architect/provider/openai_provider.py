from __future__ import annotations
"""OpenAI provider implementation."""

from collections.abc import AsyncIterator
from typing import Any

from openai import AsyncOpenAI

from vibe_architect.provider.base import (
    BaseProvider,
    ChatMessage,
    ChatResponse,
    ProviderType,
    StreamChunk,
)


class OpenAIProvider(BaseProvider):
    """OpenAI API provider (also supports OpenAI-compatible APIs like ZhipuAI GLM)."""

    def __init__(self, api_key: str, default_model: str | None = None, base_url: str | None = None, **kwargs: Any):
        """Initialize OpenAI provider.

        Args:
            api_key: OpenAI API key
            default_model: Default model to use
            base_url: Custom base URL (e.g., for ZhipuAI: https://open.bigmodel.cn/api/paas/v4/)
        """
        super().__init__(api_key, default_model, **kwargs)
        self.base_url = base_url
        client_kwargs: dict[str, Any] = {"api_key": api_key}
        if base_url:
            client_kwargs["base_url"] = base_url
        self._client = AsyncOpenAI(**client_kwargs)

    @staticmethod
    def get_provider_type() -> ProviderType:
        """Get provider type."""
        return ProviderType.OPENAI

    @staticmethod
    def get_default_model() -> str:
        """Get default model."""
        return "gpt-4"

    @staticmethod
    def list_models() -> list[str]:
        """List available models."""
        return [
            "gpt-4",
            "gpt-4-turbo",
            "gpt-4o",
            "gpt-4o-mini",
            "gpt-3.5-turbo",
            # ZhipuAI GLM models
            "glm-4",
            "glm-4-flash",
            "glm-4-plus",
            "glm-5",
            "glm-5.1",
        ]

    async def chat(
        self,
        messages: list[ChatMessage],
        model: str | None = None,
        temperature: float = 0.7,
        max_tokens: int | None = None,
        **kwargs: Any,
    ) -> ChatResponse:
        """Send a chat completion request."""
        response = await self._client.chat.completions.create(
            model=self._get_model(model),
            messages=self._prepare_messages(messages),
            temperature=temperature,
            max_tokens=max_tokens,
            **kwargs,
        )

        return ChatResponse(
            content=response.choices[0].message.content or "",
            model=response.model,
            usage={
                "prompt_tokens": response.usage.prompt_tokens if response.usage else 0,
                "completion_tokens": response.usage.completion_tokens if response.usage else 0,
                "total_tokens": response.usage.total_tokens if response.usage else 0,
            },
            finish_reason=response.choices[0].finish_reason,
        )

    async def chat_stream(
        self,
        messages: list[ChatMessage],
        model: str | None = None,
        temperature: float = 0.7,
        max_tokens: int | None = None,
        **kwargs: Any,
    ) -> AsyncIterator[StreamChunk]:
        """Send a streaming chat completion request."""
        stream = await self._client.chat.completions.create(
            model=self._get_model(model),
            messages=self._prepare_messages(messages),
            temperature=temperature,
            max_tokens=max_tokens,
            stream=True,
            **kwargs,
        )

        async for chunk in stream:
            if chunk.choices and chunk.choices[0].delta.content:
                yield StreamChunk(
                    content=chunk.choices[0].delta.content,
                    delta=True,
                )
            if chunk.choices and chunk.choices[0].finish_reason:
                yield StreamChunk(
                    content="",
                    delta=False,
                    finish_reason=chunk.choices[0].finish_reason,
                )
