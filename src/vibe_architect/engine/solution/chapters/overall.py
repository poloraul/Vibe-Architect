"""Overall architecture chapter generator."""

from __future__ import annotations

from vibe_architect.models.solution import ArchitectureDecision, MermaidDiagram, OverallArchitecture

from .base import BaseChapterGenerator


class OverallChapterGenerator(BaseChapterGenerator):
    chapter_name = "overall_architecture"
    prompt_key = "overall_architecture"

    def _get_dependencies(self) -> list[str]:
        return []

    def _parse_response(self, content: str) -> OverallArchitecture:
        data = self._extract_json(content)
        diagram = self._extract_mermaid(content)

        decisions = []
        for d in data.get("core_decisions", []):
            if isinstance(d, dict):
                decisions.append(ArchitectureDecision(
                    title=d.get("title", ""),
                    decision=d.get("decision", ""),
                    rationale=d.get("rationale", ""),
                    alternatives=d.get("alternatives", []),
                    trade_offs=d.get("trade_offs", ""),
                ))

        return OverallArchitecture(
            summary=data.get("summary", ""),
            core_decisions=decisions,
            architecture_style=data.get("architecture_style", ""),
            diagram=diagram,
        )
