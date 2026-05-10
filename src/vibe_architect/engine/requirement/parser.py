"""Requirement parser - extracts structured information from conversation."""

from __future__ import annotations

import json
from typing import Any

from vibe_architect.models import Conversation, Role
from vibe_architect.provider import BaseProvider, ChatMessage
from vibe_architect.templates import REQUIREMENT_PROMPTS, SYSTEM_PROMPTS
from vibe_architect.utils import get_logger

logger = get_logger()


class RequirementParser:
    """Extracts structured requirement information from conversation messages."""

    def __init__(self, provider: BaseProvider):
        self.provider = provider

    async def extract_info(self, conversation: Conversation) -> dict[str, Any]:
        """Extract requirement information from the conversation using LLM.

        Returns a dict with extracted fields matching the requirement model.
        """
        messages = self._build_messages(conversation)

        try:
            response = await self.provider.chat(
                messages=messages,
                temperature=0.3,
            )
            return self._parse_json_response(response.content)
        except Exception as e:
            logger.error(f"Failed to extract requirement info: {e}")
            return {}

    async def extract_from_text(self, text: str) -> dict[str, Any]:
        """Extract requirement information from a single text input."""
        prompt = REQUIREMENT_PROMPTS.get("extract_info", "").format(user_input=text)
        messages = [
            ChatMessage(role="system", content=SYSTEM_PROMPTS.get("requirement_analyzer", "")),
            ChatMessage(role="user", content=prompt),
        ]

        try:
            response = await self.provider.chat(messages=messages, temperature=0.3)
            return self._parse_json_response(response.content)
        except Exception as e:
            logger.error(f"Failed to extract from text: {e}")
            return {}

    def _build_messages(self, conversation: Conversation) -> list[ChatMessage]:
        """Build LLM messages from conversation history."""
        system_prompt = SYSTEM_PROMPTS.get("requirement_analyzer", "")

        # Gather user messages for extraction
        user_messages = [
            msg for msg in conversation.messages if msg.role in (Role.USER.value, Role.ASSISTANT.value)
        ]

        if not user_messages:
            return [ChatMessage(role="system", content=system_prompt)]

        conversation_text = "\n".join(
            f"{'用户' if msg.role == Role.USER.value else '助手'}: {msg.content}"
            for msg in user_messages
        )

        extract_prompt = REQUIREMENT_PROMPTS.get("extract_info", "").format(
            user_input=conversation_text
        )

        return [
            ChatMessage(role="system", content=system_prompt),
            ChatMessage(role="user", content=extract_prompt),
        ]

    def _parse_json_response(self, content: str) -> dict[str, Any]:
        """Parse JSON from LLM response, handling potential markdown wrapping."""
        if not content:
            return {}

        # Try direct JSON parse
        try:
            return json.loads(content)
        except json.JSONDecodeError:
            pass

        # Try extracting JSON block from markdown
        if "```" in content:
            lines = content.split("\n")
            in_json_block = False
            json_lines = []
            for line in lines:
                if line.strip().startswith("```"):
                    if in_json_block:
                        break
                    in_json_block = True
                    continue
                if in_json_block:
                    json_lines.append(line)
            if json_lines:
                try:
                    return json.loads("\n".join(json_lines))
                except json.JSONDecodeError:
                    pass

        # Try finding JSON object in the text
        if "{" in content and "}" in content:
            start = content.find("{")
            end = content.rfind("}") + 1
            try:
                return json.loads(content[start:end])
            except json.JSONDecodeError:
                pass

        logger.warning(f"Could not parse JSON from response: {content[:200]}")
        return {}
