"""Base chapter generator."""

from __future__ import annotations

import json
from typing import Any

from vibe_architect.provider import BaseProvider, ChatMessage
from vibe_architect.templates import ARCHITECTURE_PROMPTS, SYSTEM_PROMPTS
from vibe_architect.utils import get_logger

logger = get_logger()


class BaseChapterGenerator:
    """Base class for solution chapter generators."""

    # Subclasses must override
    chapter_name: str = ""
    prompt_key: str = ""

    def __init__(self, provider: BaseProvider):
        self.provider = provider

    async def generate(
        self,
        requirement_context: str,
        previous_chapters: dict[str, str] | None = None,
    ) -> dict[str, Any]:
        """Generate a chapter using the LLM.

        Returns dict with 'raw_content' (str) and 'model' (Pydantic model instance).
        """
        prompt = self._build_prompt(requirement_context, previous_chapters or {})
        messages = self._build_messages(prompt)

        response = await self.provider.chat(messages=messages, temperature=0.7)
        raw_content = response.content

        model = self._parse_response(raw_content)
        return {"raw_content": raw_content, "model": model}

    def _build_prompt(self, requirement_context: str, previous_chapters: dict[str, str]) -> str:
        """Build the prompt for this chapter, injecting previous chapter context."""
        template = ARCHITECTURE_PROMPTS.get(self.prompt_key, "")

        # Build format kwargs
        kwargs: dict[str, str] = {"requirement_context": requirement_context}

        # Inject relevant previous chapters based on dependencies
        chapter_deps = self._get_dependencies()
        for dep_key in chapter_deps:
            if dep_key in previous_chapters and previous_chapters[dep_key]:
                kwargs[dep_key] = previous_chapters[dep_key][:3000]  # Truncate to avoid token limits
            else:
                kwargs[dep_key] = "暂无"

        try:
            return template.format(**kwargs)
        except KeyError:
            # If template has placeholders we didn't fill, just use what we can
            return template.format_map({**kwargs, **{k: "暂无" for k in chapter_deps}})

    def _build_messages(self, prompt: str) -> list[ChatMessage]:
        """Build LLM message list."""
        return [
            ChatMessage(role="system", content=SYSTEM_PROMPTS.get("solution_architect", "")),
            ChatMessage(role="user", content=prompt),
        ]

    def _get_dependencies(self) -> list[str]:
        """Return list of previous chapter keys this chapter depends on."""
        return []

    def _parse_response(self, content: str):
        """Parse LLM response into the appropriate model. Override in subclasses."""
        raise NotImplementedError

    def _extract_json(self, content: str) -> dict[str, Any]:
        """Try to extract JSON from LLM response."""
        if not content:
            return {}

        # Try direct parse
        try:
            return json.loads(content)
        except json.JSONDecodeError:
            pass

        # Try from code block
        if "```" in content:
            lines = content.split("\n")
            in_block = False
            block_lines = []
            for line in lines:
                if line.strip().startswith("```"):
                    if in_block:
                        break
                    in_block = True
                    continue
                if in_block:
                    block_lines.append(line)
            if block_lines:
                try:
                    return json.loads("\n".join(block_lines))
                except json.JSONDecodeError:
                    pass

        # Try finding JSON object
        if "{" in content and "}" in content:
            start = content.find("{")
            end = content.rfind("}") + 1
            try:
                return json.loads(content[start:end])
            except json.JSONDecodeError:
                pass

        return {}

    def _extract_mermaid(self, content: str):
        """Extract Mermaid diagram from response content."""
        from vibe_architect.engine.solution.mermaid import MermaidExtractor

        extractor = MermaidExtractor()
        return extractor.extract_first_diagram(content)
