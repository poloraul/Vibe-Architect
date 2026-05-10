"""Clarification question generator."""

from __future__ import annotations

from typing import Any

from vibe_architect.models import Conversation
from vibe_architect.provider import BaseProvider, ChatMessage
from vibe_architect.templates import REQUIREMENT_PROMPTS, SYSTEM_PROMPTS
from vibe_architect.utils import get_logger

logger = get_logger()


class QuestionGenerator:
    """Generates clarification questions for incomplete requirements."""

    # Default questions for missing dimensions
    DIMENSION_QUESTIONS: dict[str, list[str]] = {
        "business_goals": [
            "系统的核心业务价值是什么？希望解决哪些关键问题？",
            "项目成功的关键指标有哪些？",
        ],
        "target_users": [
            "主要用户群体是谁？各自的规模和使用场景是什么？",
            "不同用户群体之间的交互关系是什么？",
        ],
        "core_features": [
            "系统必须具备哪些核心功能？哪些是 MVP 必需的？",
            "各功能的优先级如何排序？功能之间有哪些依赖？",
        ],
        "performance": [
            "预期的并发用户数和 QPS 是多少？对响应时间有什么要求？",
            "数据量级预期有多大？是否有峰值场景？",
        ],
        "tech_constraints": [
            "有没有特定的技术栈要求或限制？",
            "需要与哪些外部系统集成？有哪些接口标准？",
        ],
        "availability": [
            "对系统可用性有什么要求？（如 99.9% SLA）",
            "是否需要容灾和异地多活？",
        ],
        "security": [
            "是否有数据安全或合规方面的要求？",
            "对用户认证和授权有什么具体要求？",
        ],
    }

    def __init__(self, provider: BaseProvider | None = None):
        self.provider = provider

    async def generate(
        self,
        conversation: Conversation,
        missing_dimensions: list[str] | None = None,
        max_questions: int = 4,
    ) -> list[str]:
        """Generate clarification questions based on conversation context.

        Uses LLM if provider is available, otherwise falls back to template questions.
        """
        if self.provider:
            try:
                return await self._generate_with_llm(conversation, max_questions)
            except Exception as e:
                logger.error(f"LLM question generation failed, using fallback: {e}")

        return self._generate_from_templates(missing_dimensions or [], max_questions)

    async def _generate_with_llm(self, conversation: Conversation, max_questions: int) -> list[str]:
        """Generate questions using LLM."""
        # Build requirement summary from context
        requirement_summary = self._build_summary(conversation)
        answered = self._get_answered_questions(conversation)

        prompt = REQUIREMENT_PROMPTS.get("generate_questions", "").format(
            requirement_summary=requirement_summary,
            answered_questions=answered or "暂无",
        )

        messages = [
            ChatMessage(role="system", content=SYSTEM_PROMPTS.get("requirement_analyzer", "")),
            ChatMessage(role="user", content=prompt),
        ]

        response = await self.provider.chat(messages=messages, temperature=0.7)

        # Parse questions from response
        questions = []
        for line in response.content.strip().split("\n"):
            line = line.strip()
            # Remove numbering like "1. ", "1) ", "- "
            if line and not line.startswith("#"):
                clean = line.lstrip("0123456789.-) ")
                if clean and len(clean) > 5:
                    questions.append(clean)

        return questions[:max_questions]

    def _generate_from_templates(self, missing_dimensions: list[str], max_questions: int) -> list[str]:
        """Generate questions from pre-defined templates for missing dimensions."""
        questions = []
        for dim in missing_dimensions:
            if dim in self.DIMENSION_QUESTIONS:
                questions.extend(self.DIMENSION_QUESTIONS[dim][:1])  # One question per dimension

        # If no specific missing dimensions, pick the most impactful ones
        if not questions:
            for dim in ["core_features", "target_users", "performance", "tech_constraints"]:
                questions.extend(self.DIMENSION_QUESTIONS[dim][:1])

        return questions[:max_questions]

    def _build_summary(self, conversation: Conversation) -> str:
        """Build a requirement summary from conversation context."""
        parts = []
        ctx = conversation.context
        if ctx.project_name:
            parts.append(f"项目: {ctx.project_name}")
        if ctx.extracted_info:
            for key, value in ctx.extracted_info.items():
                if value:
                    parts.append(f"- {key}: {value}")
        return "\n".join(parts) if parts else "暂无需求信息"

    def _get_answered_questions(self, conversation: Conversation) -> str:
        """Get previously asked questions that have been answered."""
        pending = conversation.context.pending_questions or []
        return "\n".join(f"- {q}" for q in pending) if pending else ""
