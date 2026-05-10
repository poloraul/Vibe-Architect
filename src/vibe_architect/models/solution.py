from __future__ import annotations
"""Solution model and related types."""

from datetime import datetime
from enum import Enum
from typing import Any
from uuid import uuid4

from pydantic import BaseModel, Field


class MermaidDiagram(BaseModel):
    """A Mermaid diagram."""

    diagram_type: str  # flowchart, sequenceDiagram, classDiagram, etc.
    content: str
    description: str = ""


class ArchitectureDecision(BaseModel):
    """An architecture decision record."""

    title: str
    decision: str
    rationale: str = ""
    alternatives: list[str] = Field(default_factory=list)
    trade_offs: str = ""


class OverallArchitecture(BaseModel):
    """Overall architecture section."""

    summary: str = ""
    core_decisions: list[ArchitectureDecision] = Field(default_factory=list)
    architecture_style: str = ""
    diagram: MermaidDiagram | None = None


class BusinessDomain(BaseModel):
    """A business domain."""

    name: str
    description: str = ""
    responsibilities: list[str] = Field(default_factory=list)


class BusinessProcess(BaseModel):
    """A business process."""

    name: str
    description: str = ""
    steps: list[str] = Field(default_factory=list)


class BusinessCapability(BaseModel):
    """A business capability."""

    name: str
    description: str = ""
    maturity: str = ""


class BusinessArchitecture(BaseModel):
    """Business architecture section."""

    business_domains: list[BusinessDomain] = Field(default_factory=list)
    business_processes: list[BusinessProcess] = Field(default_factory=list)
    capabilities: list[BusinessCapability] = Field(default_factory=list)
    diagram: MermaidDiagram | None = None


class SystemComponent(BaseModel):
    """A system component."""

    name: str
    type: str  # service, database, cache, queue, etc.
    description: str = ""
    responsibilities: list[str] = Field(default_factory=list)
    technologies: list[str] = Field(default_factory=list)


class ComponentInteraction(BaseModel):
    """Interaction between components."""

    source: str
    target: str
    type: str  # sync, async, event, etc.
    description: str = ""


class TechStack(BaseModel):
    """Technology stack."""

    languages: list[str] = Field(default_factory=list)
    frameworks: list[str] = Field(default_factory=list)
    databases: list[str] = Field(default_factory=list)
    infrastructure: list[str] = Field(default_factory=list)
    tools: list[str] = Field(default_factory=list)


class TechnicalArchitecture(BaseModel):
    """Technical architecture section."""

    system_components: list[SystemComponent] = Field(default_factory=list)
    interactions: list[ComponentInteraction] = Field(default_factory=list)
    tech_stack: TechStack = Field(default_factory=TechStack)
    diagram: MermaidDiagram | None = None


class DataModel(BaseModel):
    """A data model."""

    name: str
    type: str  # relational, document, key-value, etc.
    description: str = ""
    fields: list[str] = Field(default_factory=list)


class DataFlow(BaseModel):
    """A data flow."""

    name: str
    source: str
    target: str
    description: str = ""


class StorageStrategy(BaseModel):
    """Storage strategy."""

    primary: str = ""
    cache: str = ""
    archive: str = ""


class DataArchitecture(BaseModel):
    """Data architecture section."""

    data_models: list[DataModel] = Field(default_factory=list)
    data_flow: list[DataFlow] = Field(default_factory=list)
    storage_strategy: StorageStrategy = Field(default_factory=StorageStrategy)
    diagram: MermaidDiagram | None = None


class SecurityLayer(BaseModel):
    """A security layer."""

    name: str
    description: str = ""
    measures: list[str] = Field(default_factory=list)


class SecurityArchitecture(BaseModel):
    """Security architecture section."""

    security_layers: list[SecurityLayer] = Field(default_factory=list)
    auth_mechanism: str = ""
    data_protection: str = ""
    compliance: list[str] = Field(default_factory=list)


class MonitoringStrategy(BaseModel):
    """Monitoring strategy."""

    metrics: list[str] = Field(default_factory=list)
    alerts: list[str] = Field(default_factory=list)
    logging: str = ""


class DeploymentArchitecture(BaseModel):
    """Deployment architecture section."""

    infrastructure: str = ""
    deployment_strategy: str = ""
    ci_cd: str = ""
    monitoring: MonitoringStrategy = Field(default_factory=MonitoringStrategy)
    diagram: MermaidDiagram | None = None


class ProjectPhase(BaseModel):
    """A project phase."""

    name: str
    duration: str = ""
    deliverables: list[str] = Field(default_factory=list)
    dependencies: list[str] = Field(default_factory=list)


class Milestone(BaseModel):
    """A project milestone."""

    name: str
    target_date: str = ""
    deliverables: list[str] = Field(default_factory=list)


class Risk(BaseModel):
    """A project risk."""

    description: str
    impact: str = ""
    probability: str = ""
    mitigation: str = ""


class ProjectPlan(BaseModel):
    """Project plan section."""

    phases: list[ProjectPhase] = Field(default_factory=list)
    milestones: list[Milestone] = Field(default_factory=list)
    risks: list[Risk] = Field(default_factory=list)
    resource_estimate: str = ""


class Solution(BaseModel):
    """Technical solution model."""

    id: str = Field(default_factory=lambda: str(uuid4()))
    conversation_id: str = ""
    requirement_id: str = ""
    created_at: datetime = Field(default_factory=datetime.now)

    # Solution sections
    overall_architecture: OverallArchitecture = Field(default_factory=OverallArchitecture)
    business_architecture: BusinessArchitecture = Field(default_factory=BusinessArchitecture)
    technical_architecture: TechnicalArchitecture = Field(default_factory=TechnicalArchitecture)
    data_architecture: DataArchitecture = Field(default_factory=DataArchitecture)
    security_architecture: SecurityArchitecture = Field(default_factory=SecurityArchitecture)
    deployment_architecture: DeploymentArchitecture = Field(default_factory=DeploymentArchitecture)
    project_plan: ProjectPlan = Field(default_factory=ProjectPlan)

    # Meta info
    model_used: str = ""
    generation_time: float = 0.0
    raw_content: dict[str, str] = Field(default_factory=dict)

    def to_markdown(self) -> str:
        """Convert solution to markdown document."""
        sections = []

        sections.append(f"# {self.overall_architecture.architecture_style or 'Technical Solution'}")
        sections.append(f"\n> Generated: {self.created_at.strftime('%Y-%m-%d %H:%M')}")
        sections.append(f"> Model: {self.model_used}")
        sections.append("\n---\n")

        # Overall Architecture
        sections.append("## 1. Overall Architecture\n")
        sections.append(self.overall_architecture.summary)
        if self.overall_architecture.core_decisions:
            sections.append("\n### 1.1 Core Decisions\n")
            sections.append("| Decision | Choice | Rationale |")
            sections.append("|----------|--------|-----------|")
            for d in self.overall_architecture.core_decisions:
                sections.append(f"| {d.title} | {d.decision} | {d.rationale} |")
        if self.overall_architecture.diagram:
            sections.append("\n### 1.2 Architecture Diagram\n")
            sections.append(f"```mermaid\n{self.overall_architecture.diagram.content}\n```")

        # Business Architecture
        sections.append("\n---\n## 2. Business Architecture\n")
        for domain in self.business_architecture.business_domains:
            sections.append(f"\n### {domain.name}\n{domain.description}")

        # Technical Architecture
        sections.append("\n---\n## 3. Technical Architecture\n")
        for comp in self.technical_architecture.system_components:
            sections.append(f"\n### {comp.name} ({comp.type})\n{comp.description}")

        # Data Architecture
        sections.append("\n---\n## 4. Data Architecture\n")
        for model in self.data_architecture.data_models:
            sections.append(f"\n### {model.name}\n{model.description}")

        # Security Architecture
        sections.append("\n---\n## 5. Security Architecture\n")
        sections.append(f"\n**Authentication:** {self.security_architecture.auth_mechanism}")
        sections.append(f"\n**Data Protection:** {self.security_architecture.data_protection}")

        # Deployment Architecture
        sections.append("\n---\n## 6. Deployment Architecture\n")
        sections.append(f"\n**Infrastructure:** {self.deployment_architecture.infrastructure}")
        sections.append(f"\n**Strategy:** {self.deployment_architecture.deployment_strategy}")

        # Project Plan
        sections.append("\n---\n## 7. Project Plan\n")
        for phase in self.project_plan.phases:
            sections.append(f"\n### {phase.name} ({phase.duration})")
            for d in phase.deliverables:
                sections.append(f"- {d}")

        return "\n".join(sections)
