"""Tests for solution orchestrator."""

import json
from unittest.mock import AsyncMock, MagicMock, patch

import pytest

from vibe_architect.engine.solution.orchestrator import SolutionOrchestrator, CHAPTER_ORDER
from vibe_architect.engine.solution.chapters import (
    OverallChapterGenerator,
    BusinessChapterGenerator,
    TechnicalChapterGenerator,
    DataChapterGenerator,
    SecurityChapterGenerator,
    DeploymentChapterGenerator,
    PlanningChapterGenerator,
)
from vibe_architect.models.requirement import Requirement
from vibe_architect.models.solution import (
    OverallArchitecture, ArchitectureDecision,
    BusinessArchitecture, BusinessDomain,
    TechnicalArchitecture, SystemComponent, TechStack,
    DataArchitecture, DataModel, StorageStrategy,
    SecurityArchitecture, SecurityLayer,
    DeploymentArchitecture, MonitoringStrategy,
    ProjectPlan, ProjectPhase,
)
from vibe_architect.provider.base import BaseProvider, ChatResponse


class MockProvider(BaseProvider):
    """Mock provider that tracks which chapter is being generated."""

    def __init__(self):
        super().__init__(api_key="test-key")
        self._call_count = 0

    @staticmethod
    def get_provider_type():
        from vibe_architect.provider.base import ProviderType
        return ProviderType.OPENAI

    @staticmethod
    def get_default_model():
        return "test-model"

    @staticmethod
    def list_models():
        return ["test-model"]

    async def chat(self, messages, model=None, temperature=0.7, max_tokens=None, **kwargs):
        chapter_idx = self._call_count
        self._call_count += 1

        responses = [
            json.dumps({"summary": "A microservice architecture", "architecture_style": "微服务",
                         "core_decisions": [{"title": "架构风格", "decision": "微服务", "rationale": "业务边界清晰"}]}),
            json.dumps({"business_domains": [{"name": "订单域", "description": "管理订单"}],
                         "business_processes": [{"name": "下单流程", "steps": ["选品", "支付"]}], "capabilities": []}),
            json.dumps({"system_components": [{"name": "API网关", "type": "gateway", "description": "统一入口"}],
                         "interactions": [], "tech_stack": {"languages": ["Go"], "frameworks": ["gin"], "databases": ["PostgreSQL"]}}),
            json.dumps({"data_models": [{"name": "Order", "type": "relational", "fields": ["id", "amount"]}],
                         "data_flow": [], "storage_strategy": {"primary": "PostgreSQL", "cache": "Redis"}}),
            json.dumps({"security_layers": [{"name": "网络安全", "measures": ["WAF"]}],
                         "auth_mechanism": "OAuth2.0 + JWT", "data_protection": "AES-256", "compliance": []}),
            json.dumps({"infrastructure": "Kubernetes", "deployment_strategy": "蓝绿部署",
                         "ci_cd": "GitHub Actions", "monitoring": {"metrics": ["QPS"], "alerts": ["error_rate > 1%"]}}),
            json.dumps({"phases": [{"name": "MVP", "duration": "3个月", "deliverables": ["核心功能"]}],
                         "milestones": [{"name": "MVP上线", "target_date": "2026-08-01"}],
                         "risks": [{"description": "技术选型风险", "impact": "中", "mitigation": "POC验证"}],
                         "resource_estimate": "5人团队"}),
        ]
        content = responses[chapter_idx % len(responses)]
        return ChatResponse(content=content, model="test-model")

    async def chat_stream(self, messages, model=None, temperature=0.7, max_tokens=None, **kwargs):
        resp = await self.chat(messages, model, temperature, max_tokens, **kwargs)
        yield resp.content


class TestSolutionOrchestrator:
    """Tests for SolutionOrchestrator."""

    def test_chapter_order(self):
        assert len(CHAPTER_ORDER) == 7
        assert CHAPTER_ORDER[0][0] == "overall_architecture"
        assert CHAPTER_ORDER[-1][0] == "project_plan"

    def test_chapter_label(self):
        orchestrator = SolutionOrchestrator(MockProvider())
        assert orchestrator._chapter_label("overall_architecture") == "整体架构"
        assert orchestrator._chapter_label("project_plan") == "项目计划"

    @pytest.mark.asyncio
    async def test_generate_solution(self, tmp_path):
        with patch("vibe_architect.storage.solution_store.get_solutions_dir", return_value=tmp_path / "solutions"):
            progress_log = []
            orchestrator = SolutionOrchestrator(
                MockProvider(),
                on_progress=lambda ch, msg: progress_log.append((ch, msg)),
            )

            requirement = Requirement(
                project_name="电商系统",
                description="B2C电商平台",
                business_goals=["在线销售"],
            )

            solution = await orchestrator.generate(requirement, conversation_id="conv-001")

            assert solution.conversation_id == "conv-001"
            assert solution.model_used == "test-model"
            assert solution.generation_time >= 0
            assert len(progress_log) >= 7

            # Verify structure
            assert solution.overall_architecture.architecture_style == "微服务"
            assert len(solution.business_architecture.business_domains) == 1
            assert len(solution.technical_architecture.system_components) == 1
            assert len(solution.data_architecture.data_models) == 1
            assert solution.security_architecture.auth_mechanism == "OAuth2.0 + JWT"
            assert solution.deployment_architecture.infrastructure == "Kubernetes"
            assert len(solution.project_plan.phases) == 1

            # Verify saved to disk
            sol_dir = tmp_path / "solutions" / solution.id
            assert (sol_dir / "solution.md").exists()
            assert (sol_dir / "solution.json").exists()
            assert (sol_dir / "metadata.json").exists()

    @pytest.mark.asyncio
    async def test_generate_solution_markdown_content(self, tmp_path):
        with patch("vibe_architect.storage.solution_store.get_solutions_dir", return_value=tmp_path / "solutions"):
            orchestrator = SolutionOrchestrator(MockProvider())
            requirement = Requirement(project_name="测试项目")
            solution = await orchestrator.generate(requirement)

            md_path = tmp_path / "solutions" / solution.id / "solution.md"
            content = md_path.read_text()
            assert "微服务" in content or "Technical Solution" in content

    def test_apply_chapter(self):
        orchestrator = SolutionOrchestrator(MockProvider())
        from vibe_architect.models import Solution

        solution = Solution()
        orchestrator._apply_chapter(solution, "overall_architecture", {
            "model": OverallArchitecture(summary="Test", architecture_style="test"),
        })
        assert solution.overall_architecture.summary == "Test"

        orchestrator._apply_chapter(solution, "security_architecture", {
            "model": SecurityArchitecture(auth_mechanism="JWT"),
        })
        assert solution.security_architecture.auth_mechanism == "JWT"

    def test_apply_chapter_missing_model(self):
        orchestrator = SolutionOrchestrator(MockProvider())
        from vibe_architect.models import Solution

        solution = Solution()
        # If model is missing in result, should not crash
        orchestrator._apply_chapter(solution, "overall_architecture", {"raw_content": "some text"})
        # Default values should remain
        assert solution.overall_architecture.summary == ""
