"""Technical architecture chapter generator."""

from __future__ import annotations

from vibe_architect.models.solution import (
    ComponentInteraction,
    SystemComponent,
    TechStack,
    TechnicalArchitecture,
)

from .base import BaseChapterGenerator


class TechnicalChapterGenerator(BaseChapterGenerator):
    chapter_name = "technical_architecture"
    prompt_key = "technical_architecture"

    def _get_dependencies(self) -> list[str]:
        return ["business_architecture"]

    def _parse_response(self, content: str) -> TechnicalArchitecture:
        data = self._extract_json(content)
        diagram = self._extract_mermaid(content)

        components = []
        for c in data.get("system_components", []):
            if isinstance(c, dict):
                components.append(SystemComponent(
                    name=c.get("name", ""),
                    type=c.get("type", ""),
                    description=c.get("description", ""),
                    responsibilities=c.get("responsibilities", []),
                    technologies=c.get("technologies", []),
                ))

        interactions = []
        for i in data.get("interactions", []):
            if isinstance(i, dict):
                interactions.append(ComponentInteraction(
                    source=i.get("source", ""),
                    target=i.get("target", ""),
                    type=i.get("type", ""),
                    description=i.get("description", ""),
                ))

        tech_stack_data = data.get("tech_stack", {})
        tech_stack = TechStack(
            languages=tech_stack_data.get("languages", []),
            frameworks=tech_stack_data.get("frameworks", []),
            databases=tech_stack_data.get("databases", []),
            infrastructure=tech_stack_data.get("infrastructure", []),
            tools=tech_stack_data.get("tools", []),
        ) if isinstance(tech_stack_data, dict) else TechStack()

        return TechnicalArchitecture(
            system_components=components,
            interactions=interactions,
            tech_stack=tech_stack,
            diagram=diagram,
        )
