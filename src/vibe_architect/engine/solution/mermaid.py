"""Mermaid diagram extractor and validator."""

from __future__ import annotations

import re

from vibe_architect.models.solution import MermaidDiagram

# Valid Mermaid diagram types
MERMAID_TYPES = {
    "flowchart", "graph", "sequenceDiagram", "classDiagram",
    "stateDiagram", "erDiagram", "gantt", "pie", "mindmap",
    "timeline", "quadrantChart", "sankey", "block",
}


class MermaidExtractor:
    """Extracts and validates Mermaid diagrams from LLM output."""

    def extract_diagrams(self, text: str) -> list[MermaidDiagram]:
        """Extract all Mermaid diagrams from text content.

        Looks for ```mermaid ... ``` blocks and standalone diagram declarations.
        """
        diagrams = []

        # Pattern 1: ```mermaid blocks
        pattern = r"```mermaid\s*\n(.*?)```"
        for match in re.finditer(pattern, text, re.DOTALL):
            content = match.group(1).strip()
            diagram = self._parse_diagram(content)
            if diagram:
                diagrams.append(diagram)

        # If no fenced blocks found, try finding bare diagram declarations
        if not diagrams:
            for dtype in MERMAID_TYPES:
                pattern = rf"^({dtype}\b.*)"
                for match in re.finditer(pattern, text, re.MULTILINE | re.DOTALL):
                    content = match.group(1).strip()
                    diagram = self._parse_diagram(content)
                    if diagram:
                        diagrams.append(diagram)

        return diagrams

    def extract_first_diagram(self, text: str) -> MermaidDiagram | None:
        """Extract the first Mermaid diagram from text, or None."""
        diagrams = self.extract_diagrams(text)
        return diagrams[0] if diagrams else None

    def _parse_diagram(self, content: str) -> MermaidDiagram | None:
        """Parse Mermaid content into a MermaidDiagram model."""
        if not content or len(content) < 10:
            return None

        # Determine diagram type from first line
        first_line = content.split("\n")[0].strip()
        diagram_type = "flowchart"  # default

        for dtype in MERMAID_TYPES:
            if first_line.lower().startswith(dtype.lower()):
                diagram_type = dtype
                break

        # Basic validation: must have some structure
        if diagram_type in ("flowchart", "graph"):
            if "-->" not in content and "---" not in content and "->" not in content:
                return None

        return MermaidDiagram(
            diagram_type=diagram_type,
            content=content,
            description=f"Auto-extracted {diagram_type} diagram",
        )

    def validate(self, diagram: MermaidDiagram) -> bool:
        """Basic validation of a Mermaid diagram.

        Checks that the diagram type is recognized and content is non-trivial.
        """
        if not diagram.content or len(diagram.content) < 10:
            return False

        first_line = diagram.content.split("\n")[0].strip().lower()
        return any(first_line.startswith(dtype.lower()) for dtype in MERMAID_TYPES)
