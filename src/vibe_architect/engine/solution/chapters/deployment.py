"""Deployment architecture chapter generator."""

from __future__ import annotations

from vibe_architect.models.solution import DeploymentArchitecture, MonitoringStrategy

from .base import BaseChapterGenerator


class DeploymentChapterGenerator(BaseChapterGenerator):
    chapter_name = "deployment_architecture"
    prompt_key = "deployment_architecture"

    def _get_dependencies(self) -> list[str]:
        return ["technical_architecture", "data_architecture"]

    def _parse_response(self, content: str) -> DeploymentArchitecture:
        data = self._extract_json(content)
        diagram = self._extract_mermaid(content)

        ms = data.get("monitoring", {})
        monitoring = MonitoringStrategy(
            metrics=ms.get("metrics", []),
            alerts=ms.get("alerts", []),
            logging=ms.get("logging", ""),
        ) if isinstance(ms, dict) else MonitoringStrategy()

        return DeploymentArchitecture(
            infrastructure=data.get("infrastructure", ""),
            deployment_strategy=data.get("deployment_strategy", ""),
            ci_cd=data.get("ci_cd", ""),
            monitoring=monitoring,
            diagram=diagram,
        )
