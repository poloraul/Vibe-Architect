from __future__ import annotations
"""Solution storage."""

import json
from datetime import datetime
from pathlib import Path

from vibe_architect.models import Solution
from vibe_architect.utils import generate_id, get_solutions_dir


class SolutionStore:
    """Manage solution storage."""

    def __init__(self, storage_dir: Path | None = None):
        """Initialize solution store."""
        self.storage_dir = storage_dir or get_solutions_dir()
        self.storage_dir.mkdir(parents=True, exist_ok=True)

    def _get_solution_dir(self, solution_id: str) -> Path:
        """Get directory for a solution."""
        return self.storage_dir / solution_id

    def save(self, solution: Solution) -> Path:
        """Save a solution to storage.

        Returns:
            Path to the saved solution directory
        """
        solution_dir = self._get_solution_dir(solution.id)
        solution_dir.mkdir(parents=True, exist_ok=True)

        # Save metadata
        metadata = {
            "id": solution.id,
            "conversation_id": solution.conversation_id,
            "requirement_id": solution.requirement_id,
            "created_at": solution.created_at.isoformat(),
            "model_used": solution.model_used,
            "generation_time": solution.generation_time,
        }
        with open(solution_dir / "metadata.json", "w") as f:
            json.dump(metadata, f, indent=2)

        # Save markdown document
        markdown_content = solution.to_markdown()
        with open(solution_dir / "solution.md", "w") as f:
            f.write(markdown_content)

        # Save raw JSON data
        with open(solution_dir / "solution.json", "w") as f:
            json.dump(solution.model_dump(mode="json"), f, indent=2, default=str)

        return solution_dir

    def load(self, solution_id: str) -> Solution | None:
        """Load a solution from storage."""
        solution_dir = self._get_solution_dir(solution_id)
        json_path = solution_dir / "solution.json"
        if not json_path.exists():
            return None
        with open(json_path) as f:
            data = json.load(f)
        return Solution.model_validate(data)

    def load_by_conversation(self, conversation_id: str) -> Solution | None:
        """Load solution by conversation ID."""
        for solution_dir in self.storage_dir.iterdir():
            if solution_dir.is_dir():
                metadata_path = solution_dir / "metadata.json"
                if metadata_path.exists():
                    with open(metadata_path) as f:
                        metadata = json.load(f)
                    if metadata.get("conversation_id") == conversation_id:
                        return self.load(solution_dir.name)
        return None

    def delete(self, solution_id: str) -> bool:
        """Delete a solution from storage."""
        import shutil

        solution_dir = self._get_solution_dir(solution_id)
        if solution_dir.exists():
            shutil.rmtree(solution_dir)
            return True
        return False

    def list_all(self, limit: int = 50) -> list[dict]:
        """List all solutions with basic info."""
        solutions = []
        for solution_dir in sorted(self.storage_dir.iterdir(), reverse=True, key=lambda p: p.name):
            if not solution_dir.is_dir():
                continue
            if len(solutions) >= limit:
                break
            metadata_path = solution_dir / "metadata.json"
            if metadata_path.exists():
                with open(metadata_path) as f:
                    metadata = json.load(f)
                solutions.append(metadata)
        return solutions

    def get_markdown_path(self, solution_id: str) -> Path | None:
        """Get path to the markdown file."""
        solution_dir = self._get_solution_dir(solution_id)
        md_path = solution_dir / "solution.md"
        return md_path if md_path.exists() else None
