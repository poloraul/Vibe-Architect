"""Conversation context management."""

from typing import Any

from pydantic import BaseModel

from vibe_architect.models import Conversation, ConversationContext
from vibe_architect.utils import get_logger

logger = get_logger()


class ContextManager:
    """Manages conversation context and extracted information."""

    def __init__(self):
        """Initialize context manager."""
        pass

    def update_context(
        self,
        conversation: Conversation,
        extractions: dict[str, Any],
    ) -> None:
        """Update conversation context with extracted information."""
        context = conversation.context

        # Update extracted info
        for key, value in extractions.items():
            if value is not None:
                if isinstance(value, list):
                    if key not in context.extracted_info:
                        context.extracted_info[key] = []
                    context.extracted_info[key].extend(value)
                elif isinstance(value, dict):
                    if key not in context.extracted_info:
                        context.extracted_info[key] = {}
                    context.extracted_info[key].update(value)
                else:
                    context.extracted_info[key] = value

        # Update project name if extracted
        if "project_name" in extractions:
            context.project_name = extractions["project_name"]

        # Update project type if extracted
        if "project_type" in extractions:
            context.project_type = extractions["project_type"]

        logger.debug(f"Updated context with: {list(extractions.keys())}")

    def get_context_summary(self, conversation: Conversation) -> str:
        """Get a summary of the current context."""
        context = conversation.context
        parts = []

        if context.project_name:
            parts.append(f"项目: {context.project_name}")

        if context.project_type:
            parts.append(f"类型: {context.project_type}")

        info_count = len(context.extracted_info)
        if info_count > 0:
            parts.append(f"已收集 {info_count} 项信息")

        if context.pending_questions:
            parts.append(f"{len(context.pending_questions)} 个待确认问题")

        return " | ".join(parts) if parts else "初始状态"

    def calculate_completeness(self, conversation: Conversation) -> float:
        """Calculate requirement completeness score."""
        context = conversation.context
        info = context.extracted_info

        # Define required dimensions
        dimensions = [
            "business_goals",
            "target_users",
            "core_features",
            "performance",
            "tech_constraints",
        ]

        # Count how many dimensions have data
        filled = sum(1 for dim in dimensions if info.get(dim))

        # Calculate score
        base_score = filled / len(dimensions)

        # Adjust for clarity
        clarity_bonus = min(len(info) / 10, 0.2)  # Up to 0.2 bonus for detail

        score = min(base_score + clarity_bonus, 1.0)
        context.completeness_score = score

        return score

    def calculate_clarity(self, conversation: Conversation) -> float:
        """Calculate requirement clarity score."""
        context = conversation.context

        # Start with base score
        score = 1.0

        # Reduce for pending questions
        if context.pending_questions:
            score -= len(context.pending_questions) * 0.1

        # Reduce for vague descriptions
        info = context.extracted_info
        if info.get("description"):
            desc = info["description"]
            if len(desc) < 50:
                score -= 0.1
            if any(word in desc.lower() for word in ["等等", "之类的", "可能", "也许"]):
                score -= 0.1

        context.clarity_score = max(score, 0.0)
        return context.clarity_score

    def get_missing_info(self, conversation: Conversation) -> list[str]:
        """Get list of missing information points."""
        context = conversation.context
        info = context.extracted_info

        required = {
            "business_goals": "业务目标",
            "target_users": "目标用户",
            "core_features": "核心功能",
            "performance": "性能要求",
            "tech_constraints": "技术约束",
        }

        missing = []
        for key, label in required.items():
            if not info.get(key):
                missing.append(label)

        return missing
