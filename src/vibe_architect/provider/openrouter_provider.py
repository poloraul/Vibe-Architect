from __future__ import annotations
"""OpenRouter provider implementation."""

import json
from collections.abc import AsyncIterator
from typing import Any

import aiohttp

from vibe_architect.provider.base import (
    BaseProvider,
    ChatMessage,
    ChatResponse,
    ProviderType,
    StreamChunk,
)
from vibe_architect.utils import get_logger

logger = get_logger()


class OpenRouterProvider(BaseProvider):
    """OpenRouter API provider (supports multiple models)."""

    BASE_URL = "https://openrouter.ai/api/v1"

    def __init__(self, api_key: str, default_model: str | None = None, **kwargs: Any):
        """Initialize OpenRouter provider."""
        super().__init__(api_key, default_model, **kwargs)
        self._session: aiohttp.ClientSession | None = None

    async def _get_session(self) -> aiohttp.ClientSession:
        """Get or create HTTP session."""
        if self._session is None or self._session.closed:
            self._session = aiohttp.ClientSession(
                headers={
                    "Authorization": f"Bearer {self.api_key}",
                    "Content-Type": "application/json",
                    "HTTP-Referer": "https://github.com/vibe-architect",
                    "X-Title": "Vibe Architect",
                }
            )
        return self._session

    async def close(self) -> None:
        """Close the HTTP session."""
        if self._session and not self._session.closed:
            await self._session.close()

    @staticmethod
    def get_provider_type() -> ProviderType:
        """Get provider type."""
        return ProviderType.OPENROUTER

    @staticmethod
    def get_default_model() -> str:
        """Get default model (auto selects best available)."""
        return "anthropic/claude-sonnet-4"

    @staticmethod
    def list_models() -> list[str]:
        """List popular available models."""
        return [
            "anthropic/claude-sonnet-4",
            "anthropic/claude-3.5-sonnet",
            "openai/gpt-4-turbo",
            "openai/gpt-4o",
            "google/gemini-pro-1.5",
            "meta-llama/llama-3.1-70b-instruct",
            "auto",  # Let OpenRouter choose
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
        session = await self._get_session()

        payload = {
            "model": self._get_model(model),
            "messages": self._prepare_messages(messages),
            "temperature": temperature,
        }
        if max_tokens:
            payload["max_tokens"] = max_tokens
        payload.update(kwargs)

        async with session.post(f"{self.BASE_URL}/chat/completions", json=payload) as response:
            response.raise_for_status()
            data = await response.json()

        choice = data["choices"][0]
        return ChatResponse(
            content=choice["message"]["content"],
            model=data["model"],
            usage=data.get("usage"),
            finish_reason=choice.get("finish_reason"),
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
        session = await self._get_session()

        payload = {
            "model": self._get_model(model),
            "messages": self._prepare_messages(messages),
            "temperature": temperature,
            "stream": True,
        }
        if max_tokens:
            payload["max_tokens"] = max_tokens
        payload.update(kwargs)

        async with session.post(f"{self.BASE_URL}/chat/completions", json=payload) as response:
            response.raise_for_status()

            async for line in response.content:
                line = line.strip()
                if not line or line == b"data: [DONE]":
                    continue
                if line.startswith(b"data: "):
                    try:
                        data = json.loads(line[6:])
                        if data.get("choices"):
                            delta = data["choices"][0].get("delta", {})
                            content = delta.get("content", "")
                            if content:
                                yield StreamChunk(content=content, delta=True)
                            finish = data["choices"][0].get("finish_reason")
                            if finish:
                                yield StreamChunk(content="", delta=False, finish_reason=finish)
                    except json.JSONDecodeError:
                        logger.warning(f"Failed to parse streaming response: {line}")
