"""Tests for requirement structurer."""

import pytest

from vibe_architect.engine.requirement.structurer import RequirementStructurer
from vibe_architect.models.requirement import ProjectType, Priority


class TestRequirementStructurer:
    """Tests for RequirementStructurer."""

    def test_structure_basic(self):
        structurer = RequirementStructurer()
        data = {
            "project_name": "电商系统",
            "project_type": "new",
            "description": "B2C电商平台",
            "business_goals": ["在线销售", "用户增长"],
            "core_features": [
                {"name": "商品管理", "description": "CRUD", "priority": "must"},
                {"name": "订单管理", "description": "订单流程"},
            ],
            "tech_constraints": ["云原生"],
        }

        req = structurer.structure(data, completeness_score=0.8, clarity_score=0.7)

        assert req.project_name == "电商系统"
        assert req.project_type == ProjectType.NEW
        assert len(req.business_goals) == 2
        assert len(req.core_features) == 2
        assert req.core_features[0].priority == Priority.MUST
        assert req.tech_constraints == ["云原生"]
        assert req.completeness_score == 0.8
        assert req.clarity_score == 0.7

    def test_structure_empty_input(self):
        structurer = RequirementStructurer()
        req = structurer.structure({})
        assert req.project_name == ""
        assert req.project_type == ProjectType.NEW
        assert req.business_goals == []

    def test_parse_project_type(self):
        structurer = RequirementStructurer()
        assert structurer._parse_project_type("new") == ProjectType.NEW
        assert structurer._parse_project_type("upgrade") == ProjectType.UPGRADE
        assert structurer._parse_project_type("refactor") == ProjectType.REFACTOR
        assert structurer._parse_project_type("optimize") == ProjectType.OPTIMIZE
        assert structurer._parse_project_type(None) == ProjectType.NEW
        assert structurer._parse_project_type("unknown") == ProjectType.NEW

    def test_parse_user_groups_dict(self):
        structurer = RequirementStructurer()
        groups = structurer._parse_user_groups([
            {"name": "消费者", "description": "B2C用户", "scale": "10万+"},
        ])
        assert len(groups) == 1
        assert groups[0].name == "消费者"
        assert groups[0].scale == "10万+"

    def test_parse_user_groups_string(self):
        structurer = RequirementStructurer()
        groups = structurer._parse_user_groups(["消费者", "商家"])
        assert len(groups) == 2
        assert groups[0].name == "消费者"

    def test_parse_features(self):
        structurer = RequirementStructurer()
        features = structurer._parse_features([
            {"name": "支付", "priority": "must", "dependencies": ["订单"]},
            "搜索",
        ])
        assert len(features) == 2
        assert features[0].priority == Priority.MUST
        assert features[0].dependencies == ["订单"]
        assert features[1].name == "搜索"

    def test_parse_priority(self):
        structurer = RequirementStructurer()
        assert structurer._parse_priority("must") == Priority.MUST
        assert structurer._parse_priority("必须") == Priority.MUST
        assert structurer._parse_priority("p0") == Priority.MUST
        assert structurer._parse_priority("nice") == Priority.NICE
        assert structurer._parse_priority("可选") == Priority.NICE
        assert structurer._parse_priority("should") == Priority.SHOULD
        assert structurer._parse_priority(None) == Priority.SHOULD

    def test_parse_performance(self):
        structurer = RequirementStructurer()
        perf = structurer._parse_performance({
            "expected_qps": 10000,
            "latency_target": "< 100ms P99",
            "data_volume": "10TB",
        })
        assert perf.expected_qps == 10000
        assert perf.latency_target == "< 100ms P99"

    def test_parse_availability(self):
        structurer = RequirementStructurer()
        assert structurer._parse_availability(0.999) == 0.999
        assert structurer._parse_availability("99.9%") == pytest.approx(0.999)
        assert structurer._parse_availability("99.9") == pytest.approx(0.999)
        assert structurer._parse_availability(None) == 0.0

    def test_parse_list(self):
        structurer = RequirementStructurer()
        assert structurer._parse_list(["a", "b"]) == ["a", "b"]
        assert structurer._parse_list("a, b, c") == ["a", "b", "c"]
        assert structurer._parse_list(None) == []
        assert structurer._parse_list([]) == []
