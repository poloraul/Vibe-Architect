from __future__ import annotations
"""Requirement model and related types."""

from datetime import datetime
from enum import Enum
from typing import Any
from uuid import uuid4

from pydantic import BaseModel, Field


class ProjectType(str, Enum):
    """Type of project."""

    NEW = "new"
    UPGRADE = "upgrade"
    REFACTOR = "refactor"
    OPTIMIZE = "optimize"


class Priority(str, Enum):
    """Feature priority level."""

    MUST = "must"
    SHOULD = "should"
    NICE = "nice"


class UserGroup(BaseModel):
    """Target user group."""

    name: str
    description: str = ""
    scale: str = ""
    characteristics: list[str] = Field(default_factory=list)


class Feature(BaseModel):
    """A feature requirement."""

    name: str
    description: str = ""
    priority: Priority = Priority.SHOULD
    dependencies: list[str] = Field(default_factory=list)


class PerformanceReq(BaseModel):
    """Performance requirements."""

    expected_qps: int | None = None
    latency_target: str | None = None
    data_volume: str | None = None
    concurrent_users: int | None = None


class ScalabilityReq(BaseModel):
    """Scalability requirements."""

    horizontal: bool = True
    auto_scaling: bool = False
    expected_growth: str | None = None


class TeamInfo(BaseModel):
    """Team information."""

    size: int | None = None
    experience: list[str] = Field(default_factory=list)
    availability: str | None = None


class Timeline(BaseModel):
    """Project timeline."""

    start_date: str | None = None
    mvp_deadline: str | None = None
    final_deadline: str | None = None
    phases: list[str] = Field(default_factory=list)


class Requirement(BaseModel):
    """Structured requirement model."""

    id: str = Field(default_factory=lambda: str(uuid4()))
    created_at: datetime = Field(default_factory=datetime.now)
    updated_at: datetime = Field(default_factory=datetime.now)

    # Basic info
    project_name: str = ""
    project_type: ProjectType = ProjectType.NEW
    description: str = ""

    # Business dimensions
    business_goals: list[str] = Field(default_factory=list)
    target_users: list[UserGroup] = Field(default_factory=list)
    core_features: list[Feature] = Field(default_factory=list)

    # Non-functional requirements
    performance: PerformanceReq = Field(default_factory=PerformanceReq)
    availability: float = 0.0
    scalability: ScalabilityReq = Field(default_factory=ScalabilityReq)

    # Constraints
    tech_constraints: list[str] = Field(default_factory=list)
    integrations: list[str] = Field(default_factory=list)
    team_info: TeamInfo = Field(default_factory=TeamInfo)
    timeline: Timeline = Field(default_factory=Timeline)

    # Validation info
    completeness_score: float = 0.0
    clarity_score: float = 0.0
    pending_questions: list[str] = Field(default_factory=list)

    # Raw extraction data
    raw_extractions: dict[str, Any] = Field(default_factory=dict)

    def to_prompt_context(self) -> str:
        """Convert requirement to a formatted string for LLM prompts."""
        sections = []

        sections.append(f"# Project: {self.project_name}")
        sections.append(f"Type: {self.project_type.value}")
        sections.append(f"Description: {self.description}")

        if self.business_goals:
            sections.append("\n## Business Goals")
            for goal in self.business_goals:
                sections.append(f"- {goal}")

        if self.target_users:
            sections.append("\n## Target Users")
            for user in self.target_users:
                sections.append(f"- {user.name}: {user.description} (Scale: {user.scale})")

        if self.core_features:
            sections.append("\n## Core Features")
            for feature in self.core_features:
                sections.append(f"- [{feature.priority.value}] {feature.name}: {feature.description}")

        if self.tech_constraints:
            sections.append("\n## Technical Constraints")
            for constraint in self.tech_constraints:
                sections.append(f"- {constraint}")

        if self.integrations:
            sections.append("\n## Integrations")
            for integration in self.integrations:
                sections.append(f"- {integration}")

        return "\n".join(sections)
