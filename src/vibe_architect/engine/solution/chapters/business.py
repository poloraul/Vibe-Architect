"""Business architecture chapter generator."""

from __future__ import annotations

from vibe_architect.models.solution import (
    BusinessArchitecture,
    BusinessCapability,
    BusinessDomain,
    BusinessProcess,
)

from .base import BaseChapterGenerator


class BusinessChapterGenerator(BaseChapterGenerator):
    chapter_name = "business_architecture"
    prompt_key = "business_architecture"

    def _get_dependencies(self) -> list[str]:
        return ["overall_architecture"]

    def _parse_response(self, content: str) -> BusinessArchitecture:
        data = self._extract_json(content)
        diagram = self._extract_mermaid(content)

        domains = []
        for d in data.get("business_domains", []):
            if isinstance(d, dict):
                domains.append(BusinessDomain(
                    name=d.get("name", ""),
                    description=d.get("description", ""),
                    responsibilities=d.get("responsibilities", []),
                ))

        processes = []
        for p in data.get("business_processes", []):
            if isinstance(p, dict):
                processes.append(BusinessProcess(
                    name=p.get("name", ""),
                    description=p.get("description", ""),
                    steps=p.get("steps", []),
                ))

        capabilities = []
        for c in data.get("capabilities", []):
            if isinstance(c, dict):
                capabilities.append(BusinessCapability(
                    name=c.get("name", ""),
                    description=c.get("description", ""),
                    maturity=c.get("maturity", ""),
                ))

        return BusinessArchitecture(
            business_domains=domains,
            business_processes=processes,
            capabilities=capabilities,
            diagram=diagram,
        )
