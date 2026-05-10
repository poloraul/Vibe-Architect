"""Project plan chapter generator."""

from __future__ import annotations

from vibe_architect.models.solution import Milestone, ProjectPhase, ProjectPlan, Risk

from .base import BaseChapterGenerator


class PlanningChapterGenerator(BaseChapterGenerator):
    chapter_name = "project_plan"
    prompt_key = "project_plan"

    def _get_dependencies(self) -> list[str]:
        return ["overall_architecture"]

    def _parse_response(self, content: str) -> ProjectPlan:
        data = self._extract_json(content)

        phases = []
        for p in data.get("phases", []):
            if isinstance(p, dict):
                phases.append(ProjectPhase(
                    name=p.get("name", ""),
                    duration=p.get("duration", ""),
                    deliverables=p.get("deliverables", []),
                    dependencies=p.get("dependencies", []),
                ))

        milestones = []
        for m in data.get("milestones", []):
            if isinstance(m, dict):
                milestones.append(Milestone(
                    name=m.get("name", ""),
                    target_date=m.get("target_date", ""),
                    deliverables=m.get("deliverables", []),
                ))

        risks = []
        for r in data.get("risks", []):
            if isinstance(r, dict):
                risks.append(Risk(
                    description=r.get("description", ""),
                    impact=r.get("impact", ""),
                    probability=r.get("probability", ""),
                    mitigation=r.get("mitigation", ""),
                ))

        return ProjectPlan(
            phases=phases,
            milestones=milestones,
            risks=risks,
            resource_estimate=data.get("resource_estimate", ""),
        )
