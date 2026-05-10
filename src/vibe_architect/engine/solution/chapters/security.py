"""Security architecture chapter generator."""

from __future__ import annotations

from vibe_architect.models.solution import SecurityArchitecture, SecurityLayer

from .base import BaseChapterGenerator


class SecurityChapterGenerator(BaseChapterGenerator):
    chapter_name = "security_architecture"
    prompt_key = "security_architecture"

    def _get_dependencies(self) -> list[str]:
        return ["technical_architecture"]

    def _parse_response(self, content: str) -> SecurityArchitecture:
        data = self._extract_json(content)

        layers = []
        for l in data.get("security_layers", []):
            if isinstance(l, dict):
                layers.append(SecurityLayer(
                    name=l.get("name", ""),
                    description=l.get("description", ""),
                    measures=l.get("measures", []),
                ))

        return SecurityArchitecture(
            security_layers=layers,
            auth_mechanism=data.get("auth_mechanism", ""),
            data_protection=data.get("data_protection", ""),
            compliance=data.get("compliance", []),
        )
