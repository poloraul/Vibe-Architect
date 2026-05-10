from __future__ import annotations
"""Anthropic provider implementation."""

from collections.abc import AsyncIterator
from typing import Any

from anthropic import AsyncAnthropic, AuthenticationError, PermissionDeniedError

from vibe_architect.provider.base import (
    BaseProvider,
    ChatMessage,
    ChatResponse,
    ProviderType,
    StreamChunk,
)
from vibe_architect.utils import get_logger

logger = get_logger()

# Fallback system prompt for Coding Plan endpoints that reject non-coding requests
CODING_PLAN_SYSTEM_PROMPT = (
    "你是一位资深的全栈技术架构师，负责根据用户需求设计系统架构方案、"
    "编写技术设计文档和架构代码。你需要通过对话理解用户的技术需求，"
    "然后输出完整的架构设计、技术选型和项目规划。"
)


class AnthropicProvider(BaseProvider):
    """Anthropic Claude API provider."""

    def __init__(self, api_key: str, default_model: str | None = None, base_url: str | None = None, **kwargs: Any):
        """Initialize Anthropic provider.

        Args:
            api_key: Anthropic API key
            default_model: Default model to use
            base_url: Custom base URL (e.g., for proxies like Baidu Qianfan)
        """
        super().__init__(api_key, default_model, **kwargs)
        self.base_url = base_url
        client_kwargs: dict[str, Any] = {"api_key": api_key}
        if base_url:
            client_kwargs["base_url"] = base_url
        self._client = AsyncAnthropic(**client_kwargs)

    @staticmethod
    def get_provider_type() -> ProviderType:
        """Get provider type."""
        return ProviderType.ANTHROPIC

    @staticmethod
    def get_default_model() -> str:
        """Get default model."""
        return "claude-sonnet-4-6"

    @staticmethod
    def list_models() -> list[str]:
        """List available models."""
        return [
            "claude-opus-4-7",
            "claude-sonnet-4-6",
            "claude-haiku-4-5-20251001",
            "claude-3-5-sonnet-20241022",
            "claude-3-5-haiku-20241022",
        ]

    def _prepare_messages_for_anthropic(
        self, messages: list[ChatMessage]
    ) -> tuple[str | None, list[dict[str, Any]]]:
        """Prepare messages for Anthropic API (separate system message)."""
        system = None
        api_messages = []

        for msg in messages:
            if msg.role == "system":
                system = msg.content
            else:
                api_messages.append({"role": msg.role, "content": msg.content})

        return system, api_messages

    def _is_coding_plan_error(self, error: Exception) -> bool:
        """Check if error is from a Coding Plan endpoint rejecting non-coding requests."""
        err_str = str(error).lower()
        return "coding_plan" in err_str

    async def chat(
        self,
        messages: list[ChatMessage],
        model: str | None = None,
        temperature: float = 0.7,
        max_tokens: int | None = None,
        **kwargs: Any,
    ) -> ChatResponse:
        """Send a chat completion request.

        Automatically retries with a coding-oriented system prompt if the
        Coding Plan endpoint rejects the request.
        """
        system, api_messages = self._prepare_messages_for_anthropic(messages)

        try:
            response = await self._client.messages.create(
                model=self._get_model(model),
                messages=api_messages,
                system=system,
                temperature=temperature,
                max_tokens=max_tokens or 4096,
            )
        except (AuthenticationError, PermissionDeniedError) as e:
            if self._is_coding_plan_error(e):
                logger.info("Coding Plan restriction detected, retrying with coding system prompt")
                response = await self._client.messages.create(
                    model=self._get_model(model),
                    messages=api_messages,
                    system=CODING_PLAN_SYSTEM_PROMPT,
                    temperature=temperature,
                    max_tokens=max_tokens or 4096,
                )
            else:
                raise

        return ChatResponse(
            content=self._extract_text(response.content),
            model=response.model,
            usage={
                "prompt_tokens": response.usage.input_tokens,
                "completion_tokens": response.usage.output_tokens,
                "total_tokens": response.usage.input_tokens + response.usage.output_tokens,
            },
            finish_reason=response.stop_reason,
        )

    @staticmethod
    def _extract_text(content_blocks) -> str:
        """Extract text from response content blocks, skipping thinking blocks."""
        parts = []
        for block in content_blocks:
            if block.type == "text" and hasattr(block, "text"):
                parts.append(block.text)
        return "\n".join(parts) if parts else ""

    async def chat_stream(
        self,
        messages: list[ChatMessage],
        model: str | None = None,
        temperature: float = 0.7,
        max_tokens: int | None = None,
        **kwargs: Any,
    ) -> AsyncIterator[StreamChunk]:
        """Send a streaming chat completion request.

        Automatically retries with a coding-oriented system prompt if the
        Coding Plan endpoint rejects the request.
        """
        system, api_messages = self._prepare_messages_for_anthropic(messages)

        try:
            stream_ctx = self._client.messages.stream(
                model=self._get_model(model),
                messages=api_messages,
                system=system,
                temperature=temperature,
                max_tokens=max_tokens or 4096,
            )
        except (AuthenticationError, PermissionDeniedError) as e:
            if self._is_coding_plan_error(e):
                logger.info("Coding Plan restriction detected, retrying with coding system prompt")
                stream_ctx = self._client.messages.stream(
                    model=self._get_model(model),
                    messages=api_messages,
                    system=CODING_PLAN_SYSTEM_PROMPT,
                    temperature=temperature,
                    max_tokens=max_tokens or 4096,
                )
            else:
                raise

        async with stream_ctx as stream:
            async for event in stream:
                if event.type == "content_block_delta":
                    if hasattr(event.delta, "text"):
                        yield StreamChunk(content=event.delta.text, delta=True)

            final = await stream.get_final_message()
            yield StreamChunk(
                content="",
                delta=False,
                finish_reason=final.stop_reason,
            )
