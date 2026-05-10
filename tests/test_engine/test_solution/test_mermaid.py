"""Tests for Mermaid diagram extractor."""

import pytest

from vibe_architect.engine.solution.mermaid import MermaidExtractor
from vibe_architect.models.solution import MermaidDiagram


class TestMermaidExtractor:
    """Tests for MermaidExtractor."""

    def test_extract_fenced_flowchart(self):
        text = """Some text
```mermaid
flowchart TB
    A[Start] --> B[Process]
    B --> C[End]
```
More text"""
        extractor = MermaidExtractor()
        diagrams = extractor.extract_diagrams(text)
        assert len(diagrams) == 1
        assert diagrams[0].diagram_type == "flowchart"
        assert "A[Start]" in diagrams[0].content

    def test_extract_fenced_sequence_diagram(self):
        text = """```mermaid
sequenceDiagram
    participant A
    participant B
    A->>B: Hello
```"""
        extractor = MermaidExtractor()
        diagrams = extractor.extract_diagrams(text)
        assert len(diagrams) == 1
        assert diagrams[0].diagram_type == "sequenceDiagram"

    def test_extract_no_diagrams(self):
        extractor = MermaidExtractor()
        diagrams = extractor.extract_diagrams("No diagrams here")
        assert diagrams == []

    def test_extract_first_diagram(self):
        text = """```mermaid
flowchart LR
    X --> Y
```"""
        extractor = MermaidExtractor()
        diagram = extractor.extract_first_diagram(text)
        assert diagram is not None
        assert diagram.diagram_type == "flowchart"

    def test_extract_first_diagram_none(self):
        extractor = MermaidExtractor()
        assert extractor.extract_first_diagram("no diagrams") is None

    def test_validate_valid_diagram(self):
        diagram = MermaidDiagram(
            diagram_type="flowchart",
            content="flowchart TB\n    A --> B",
        )
        extractor = MermaidExtractor()
        assert extractor.validate(diagram) is True

    def test_validate_empty_diagram(self):
        diagram = MermaidDiagram(diagram_type="flowchart", content="")
        extractor = MermaidExtractor()
        assert extractor.validate(diagram) is False

    def test_validate_short_content(self):
        diagram = MermaidDiagram(diagram_type="flowchart", content="hi")
        extractor = MermaidExtractor()
        assert extractor.validate(diagram) is False

    def test_parse_diagram_invalid_flowchart(self):
        """A flowchart without arrows is not valid."""
        extractor = MermaidExtractor()
        result = extractor._parse_diagram("flowchart TB\n    A[Start]")
        assert result is None

    def test_multiple_diagrams(self):
        text = """```mermaid
flowchart TB
    A --> B
```

Some text

```mermaid
sequenceDiagram
    A->>B: Hello
```"""
        extractor = MermaidExtractor()
        diagrams = extractor.extract_diagrams(text)
        assert len(diagrams) == 2
        assert diagrams[0].diagram_type == "flowchart"
        assert diagrams[1].diagram_type == "sequenceDiagram"
