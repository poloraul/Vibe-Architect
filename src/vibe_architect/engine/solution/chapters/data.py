"""Data architecture chapter generator."""

from __future__ import annotations

from vibe_architect.models.solution import DataArchitecture, DataFlow, DataModel, StorageStrategy

from .base import BaseChapterGenerator


class DataChapterGenerator(BaseChapterGenerator):
    chapter_name = "data_architecture"
    prompt_key = "data_architecture"

    def _get_dependencies(self) -> list[str]:
        return ["business_architecture", "technical_architecture"]

    def _parse_response(self, content: str) -> DataArchitecture:
        data = self._extract_json(content)
        diagram = self._extract_mermaid(content)

        models = []
        for m in data.get("data_models", []):
            if isinstance(m, dict):
                models.append(DataModel(
                    name=m.get("name", ""),
                    type=m.get("type", ""),
                    description=m.get("description", ""),
                    fields=m.get("fields", []),
                ))

        flows = []
        for f in data.get("data_flow", []):
            if isinstance(f, dict):
                flows.append(DataFlow(
                    name=f.get("name", ""),
                    source=f.get("source", ""),
                    target=f.get("target", ""),
                    description=f.get("description", ""),
                ))

        ss = data.get("storage_strategy", {})
        storage_strategy = StorageStrategy(
            primary=ss.get("primary", ""),
            cache=ss.get("cache", ""),
            archive=ss.get("archive", ""),
        ) if isinstance(ss, dict) else StorageStrategy()

        return DataArchitecture(
            data_models=models,
            data_flow=flows,
            storage_strategy=storage_strategy,
            diagram=diagram,
        )
