from __future__ import annotations
"""Base LLM provider interface."""

from abc import ABC, abstractmethod
from collections.abc import AsyncIterator
from dataclasses import dataclass
from enum import Enum
from typing import Any


class ProviderType(str, Enum):
    """Supported LLM provider types."""

    OPENAI = "openai"
    ANTHROPIC = "anthropic"
    OPENROUTER = "openrouter"


@dataclass
class ChatMessage:
    """A chat message for LLM API."""

    role: str  # user, assistant, system
    content: str

    def to_dict(self) -> dict[str, str]:
        """Convert to dictionary."""
        return {"role": self.role, "content": self.content}


@dataclass
class ChatResponse:
    """Response from LLM chat."""

    content: str
    model: str
    usage: dict[str, int] | None = None
    finish_reason: str | None = None


@dataclass
class StreamChunk:
    """A chunk from streaming response."""

    content: str
    delta: bool = True
    finish_reason: str | None = None


class BaseProvider(ABC):
    """Abstract base class for LLM providers."""

    def __init__(self, api_key: str, default_model: str | None = None, **kwargs: Any):
        """Initialize provider with API key and options."""
        self.api_key = api_key
        self.default_model = default_model or self.get_default_model()
        self.options = kwargs

    @staticmethod
    @abstractmethod
    def get_provider_type() -> ProviderType:
        """Get the provider type identifier."""
        pass

    @staticmethod
    @abstractmethod
    def get_default_model() -> str:
        """Get the default model for this provider."""
        pass

    @staticmethod
    @abstractmethod
    def list_models() -> list[str]:
        """List available models for this provider."""
        pass

    @abstractmethod
    async def chat(
        self,
        messages: list[ChatMessage],
        model: str | None = None,
        temperature: float = 0.7,
        max_tokens: int | None = None,
        **kwargs: Any,
    ) -> ChatResponse:
        """Send a chat completion request.

        Args:
            messages: List of chat messages
            model: Model to use (defaults to default_model)
            temperature: Sampling temperature (0-1)
            max_tokens: Maximum tokens to generate
            **kwargs: Additional provider-specific options

        Returns:
            ChatResponse with generated content
        """
        pass

    @abstractmethod
    async def chat_stream(
        self,
        messages: list[ChatMessage],
        model: str | None = None,
        temperature: float = 0.7,
        max_tokens: int | None = None,
        **kwargs: Any,
    ) -> AsyncIterator[StreamChunk]:
        """Send a streaming chat completion request.

        Args:
            messages: List of chat messages
            model: Model to use (defaults to default_model)
            temperature: Sampling temperature (0-1)
            max_tokens: Maximum tokens to generate
            **kwargs: Additional provider-specific options

        Yields:
            StreamChunk objects with partial content
        """
        pass

    def _get_model(self, model: str | None) -> str:
        """Get model to use, falling back to default."""
        return model or self.default_model

    def _prepare_messages(self, messages: list[ChatMessage]) -> list[dict[str, str]]:
        """Prepare messages for API call."""
        return [msg.to_dict() for msg in messages]
