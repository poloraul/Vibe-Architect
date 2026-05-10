"""Requirement structurer - converts raw extractions into structured Requirement model."""

from __future__ import annotations

from vibe_architect.models import (
    Feature,
    PerformanceReq,
    Priority,
    ProjectType,
    Requirement,
    ScalabilityReq,
    TeamInfo,
    Timeline,
    UserGroup,
)
from vibe_architect.utils import get_logger

logger = get_logger()


class RequirementStructurer:
    """Converts raw extracted data into a structured Requirement model."""

    def structure(self, extracted_info: dict, completeness_score: float = 0.0, clarity_score: float = 0.0) -> Requirement:
        """Build a Requirement model from raw extracted information."""
        return Requirement(
            project_name=extracted_info.get("project_name", ""),
            project_type=self._parse_project_type(extracted_info.get("project_type", "")),
            description=extracted_info.get("description", ""),
            business_goals=self._parse_list(extracted_info.get("business_goals")),
            target_users=self._parse_user_groups(extracted_info.get("target_users")),
            core_features=self._parse_features(extracted_info.get("core_features")),
            performance=self._parse_performance(extracted_info.get("performance")),
            availability=self._parse_availability(extracted_info.get("availability")),
            scalability=self._parse_scalability(extracted_info.get("scalability")),
            tech_constraints=self._parse_list(extracted_info.get("tech_constraints")),
            integrations=self._parse_list(extracted_info.get("integrations")),
            team_info=self._parse_team_info(extracted_info.get("team_info")),
            timeline=self._parse_timeline(extracted_info.get("timeline")),
            completeness_score=completeness_score,
            clarity_score=clarity_score,
            pending_questions=self._parse_list(extracted_info.get("pending_questions")),
            raw_extractions=extracted_info,
        )

    def _parse_project_type(self, value: str | None) -> ProjectType:
        if not value:
            return ProjectType.NEW
        value_lower = str(value).lower().strip()
        for pt in ProjectType:
            if pt.value in value_lower:
                return pt
        return ProjectType.NEW

    def _parse_list(self, value) -> list[str]:
        if not value:
            return []
        if isinstance(value, list):
            return [str(item) for item in value if item]
        if isinstance(value, str):
            return [item.strip() for item in value.split(",") if item.strip()]
        return [str(value)]

    def _parse_user_groups(self, value) -> list[UserGroup]:
        if not value:
            return []
        if isinstance(value, list):
            groups = []
            for item in value:
                if isinstance(item, dict):
                    groups.append(UserGroup(
                        name=item.get("name", ""),
                        description=item.get("description", ""),
                        scale=item.get("scale", ""),
                        characteristics=item.get("characteristics", []),
                    ))
                elif isinstance(item, str):
                    groups.append(UserGroup(name=item))
            return groups
        return []

    def _parse_features(self, value) -> list[Feature]:
        if not value:
            return []
        if isinstance(value, list):
            features = []
            for item in value:
                if isinstance(item, dict):
                    features.append(Feature(
                        name=item.get("name", ""),
                        description=item.get("description", ""),
                        priority=self._parse_priority(item.get("priority")),
                        dependencies=item.get("dependencies", []),
                    ))
                elif isinstance(item, str):
                    features.append(Feature(name=item))
            return features
        return []

    def _parse_priority(self, value) -> Priority:
        if not value:
            return Priority.SHOULD
        value_lower = str(value).lower().strip()
        if "must" in value_lower or "必须" in value_lower or "p0" in value_lower:
            return Priority.MUST
        if "nice" in value_lower or "可选" in value_lower or "p2" in value_lower:
            return Priority.NICE
        return Priority.SHOULD

    def _parse_performance(self, value) -> PerformanceReq:
        if not value or not isinstance(value, dict):
            return PerformanceReq()
        return PerformanceReq(
            expected_qps=self._safe_int(value.get("expected_qps")),
            latency_target=value.get("latency_target"),
            data_volume=value.get("data_volume"),
            concurrent_users=self._safe_int(value.get("concurrent_users")),
        )

    def _parse_availability(self, value) -> float:
        if value is None:
            return 0.0
        if isinstance(value, (int, float)):
            return float(value)
        # Parse strings like "99.9%" or "99.9"
        s = str(value).strip().replace("%", "")
        try:
            v = float(s)
            return v if v <= 1.0 else v / 100.0
        except ValueError:
            return 0.0

    def _parse_scalability(self, value) -> ScalabilityReq:
        if not value or not isinstance(value, dict):
            return ScalabilityReq()
        return ScalabilityReq(
            horizontal=value.get("horizontal", True),
            auto_scaling=value.get("auto_scaling", False),
            expected_growth=value.get("expected_growth"),
        )

    def _parse_team_info(self, value) -> TeamInfo:
        if not value or not isinstance(value, dict):
            return TeamInfo()
        return TeamInfo(
            size=self._safe_int(value.get("size")),
            experience=value.get("experience", []),
            availability=value.get("availability"),
        )

    def _parse_timeline(self, value) -> Timeline:
        if not value or not isinstance(value, dict):
            return Timeline()
        return Timeline(
            start_date=value.get("start_date"),
            mvp_deadline=value.get("mvp_deadline"),
            final_deadline=value.get("final_deadline"),
            phases=value.get("phases", []),
        )

    @staticmethod
    def _safe_int(value) -> int | None:
        if value is None:
            return None
        try:
            return int(value)
        except (ValueError, TypeError):
            return None
