"""Requirement validator - validates completeness and consistency."""

from __future__ import annotations

import json
from typing import Any

from vibe_architect.models import Conversation
from vibe_architect.provider import BaseProvider, ChatMessage
from vibe_architect.templates import REQUIREMENT_PROMPTS, SYSTEM_PROMPTS
from vibe_architect.utils import get_logger

logger = get_logger()


class RequirementValidator:
    """Validates requirement completeness and consistency using LLM."""

    # Dimensions that must be covered for a complete requirement
    REQUIRED_DIMENSIONS = [
        "business_goals",
        "target_users",
        "core_features",
        "performance",
        "tech_constraints",
    ]

    def __init__(self, provider: BaseProvider | None = None):
        self.provider = provider

    async def check_completeness(self, requirement_summary: str) -> dict[str, Any]:
        """Use LLM to evaluate requirement completeness.

        Returns dict with completeness_score, clarity_score, missing_aspects, ready_for_solution.
        """
        if not self.provider:
            return self._local_completeness_check(requirement_summary)

        prompt = REQUIREMENT_PROMPTS.get("check_completeness", "").format(
            requirement_summary=requirement_summary
        )
        messages = [
            ChatMessage(role="system", content=SYSTEM_PROMPTS.get("requirement_analyzer", "")),
            ChatMessage(role="user", content=prompt),
        ]

        try:
            response = await self.provider.chat(messages=messages, temperature=0.3)
            return self._parse_json_response(response.content)
        except Exception as e:
            logger.error(f"LLM completeness check failed, falling back to local: {e}")
            return self._local_completeness_check(requirement_summary)

    def _local_completeness_check(self, requirement_summary: str) -> dict[str, Any]:
        """Local heuristic completeness check as fallback."""
        summary_lower = requirement_summary.lower()
        found = sum(1 for dim in self.REQUIRED_DIMENSIONS if dim in summary_lower)
        completeness = found / len(self.REQUIRED_DIMENSIONS)

        return {
            "completeness_score": round(completeness, 2),
            "clarity_score": 0.5 if completeness > 0.3 else 0.2,
            "missing_aspects": [d for d in self.REQUIRED_DIMENSIONS if d not in summary_lower],
            "ready_for_solution": completeness >= 0.8,
            "reason": f"Found {found}/{len(self.REQUIRED_DIMENSIONS)} required dimensions",
        }

    def validate_consistency(self, requirement_data: dict[str, Any]) -> list[str]:
        """Check for internal contradictions in requirement data.

        Returns list of inconsistency descriptions (empty if consistent).
        """
        issues = []

        # Check timeline vs scope
        features = requirement_data.get("core_features", [])
        timeline = requirement_data.get("timeline", {})
        if isinstance(features, list) and isinstance(timeline, dict):
            if len(features) > 10 and timeline.get("mvp_deadline"):
                issues.append("大量核心功能与紧凑的 MVP 时间线可能存在冲突")

        # Check performance vs architecture
        performance = requirement_data.get("performance", {})
        if isinstance(performance, dict):
            qps = performance.get("expected_qps")
            if isinstance(qps, (int, float)) and qps > 10000:
                tech = requirement_data.get("tech_constraints", [])
                if isinstance(tech, list) and not any("微服务" in str(t) or "分布式" in str(t) for t in tech):
                    issues.append(f"高 QPS ({qps}) 可能需要分布式/微服务架构支持")

        return issues

    def _parse_json_response(self, content: str) -> dict[str, Any]:
        """Parse JSON from LLM response."""
        if not content:
            return self._local_completeness_check("")

        try:
            return json.loads(content)
        except json.JSONDecodeError:
            pass

        if "{" in content and "}" in content:
            start = content.find("{")
            end = content.rfind("}") + 1
            try:
                return json.loads(content[start:end])
            except json.JSONDecodeError:
                pass

        return self._local_completeness_check("")
