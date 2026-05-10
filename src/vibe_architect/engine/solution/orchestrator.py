"""Solution generation orchestrator."""

from __future__ import annotations

import time
from typing import Any, Callable

from vibe_architect.models import Requirement, Solution
from vibe_architect.provider import BaseProvider
from vibe_architect.storage import SolutionStore
from vibe_architect.utils import get_logger

from .chapters import (
    BusinessChapterGenerator,
    DataChapterGenerator,
    DeploymentChapterGenerator,
    OverallChapterGenerator,
    PlanningChapterGenerator,
    SecurityChapterGenerator,
    TechnicalChapterGenerator,
)
from .mermaid import MermaidExtractor

logger = get_logger()

# Chapter generation order based on dependencies
CHAPTER_ORDER = [
    ("overall_architecture", OverallChapterGenerator),
    ("business_architecture", BusinessChapterGenerator),
    ("technical_architecture", TechnicalChapterGenerator),
    ("data_architecture", DataChapterGenerator),
    ("security_architecture", SecurityChapterGenerator),
    ("deployment_architecture", DeploymentChapterGenerator),
    ("project_plan", PlanningChapterGenerator),
]


class SolutionOrchestrator:
    """Orchestrates the sequential generation of solution chapters."""

    def __init__(
        self,
        provider: BaseProvider,
        on_progress: Callable[[str, str], None] | None = None,
    ):
        self.provider = provider
        self.on_progress = on_progress
        self.mermaid_extractor = MermaidExtractor()
        self.generated_chapters: dict[str, str] = {}

    async def generate(
        self,
        requirement: Requirement,
        conversation_id: str = "",
    ) -> Solution:
        """Generate a complete technical solution from a requirement.

        Each chapter is generated sequentially, with later chapters
        receiving the content of earlier ones as context.
        """
        start_time = time.time()
        self.generated_chapters = {}

        solution = Solution(
            conversation_id=conversation_id,
            requirement_id=requirement.id,
            model_used=self.provider.default_model,
        )

        requirement_context = requirement.to_prompt_context()

        for chapter_name, generator_cls in CHAPTER_ORDER:
            chapter_label = self._chapter_label(chapter_name)
            self._progress(chapter_name, f"Generating {chapter_label}...")

            generator = generator_cls(self.provider)
            try:
                chapter_result = await generator.generate(
                    requirement_context=requirement_context,
                    previous_chapters=dict(self.generated_chapters),
                )

                # Store raw content for cross-referencing
                self.generated_chapters[chapter_name] = chapter_result.get("raw_content", "")

                # Apply to solution model
                self._apply_chapter(solution, chapter_name, chapter_result)

                self._progress(chapter_name, f"✓ {chapter_label}")

            except Exception as e:
                logger.error(f"Failed to generate {chapter_name}: {e}")
                self._progress(chapter_name, f"✗ {chapter_label} (failed)")
                self._apply_chapter(solution, chapter_name, {"raw_content": f"Generation failed: {e}"})

        # Save raw content
        solution.raw_content = dict(self.generated_chapters)
        solution.generation_time = round(time.time() - start_time, 2)

        # Save to storage
        store = SolutionStore()
        saved_path = store.save(solution)
        logger.info(f"Solution saved to {saved_path}")

        return solution

    def _apply_chapter(self, solution: Solution, chapter_name: str, result: dict[str, Any]) -> None:
        """Apply generated chapter data to the solution model."""
        if chapter_name == "overall_architecture":
            solution.overall_architecture = result.get("model") or solution.overall_architecture
        elif chapter_name == "business_architecture":
            solution.business_architecture = result.get("model") or solution.business_architecture
        elif chapter_name == "technical_architecture":
            solution.technical_architecture = result.get("model") or solution.technical_architecture
        elif chapter_name == "data_architecture":
            solution.data_architecture = result.get("model") or solution.data_architecture
        elif chapter_name == "security_architecture":
            solution.security_architecture = result.get("model") or solution.security_architecture
        elif chapter_name == "deployment_architecture":
            solution.deployment_architecture = result.get("model") or solution.deployment_architecture
        elif chapter_name == "project_plan":
            solution.project_plan = result.get("model") or solution.project_plan

    def _chapter_label(self, chapter_name: str) -> str:
        """Get human-readable label for a chapter."""
        labels = {
            "overall_architecture": "整体架构",
            "business_architecture": "业务架构",
            "technical_architecture": "技术架构",
            "data_architecture": "数据架构",
            "security_architecture": "安全架构",
            "deployment_architecture": "部署架构",
            "project_plan": "项目计划",
        }
        return labels.get(chapter_name, chapter_name)

    def _progress(self, chapter: str, message: str) -> None:
        """Report progress."""
        if self.on_progress:
            self.on_progress(chapter, message)
