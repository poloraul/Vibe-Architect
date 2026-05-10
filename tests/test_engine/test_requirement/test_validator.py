"""Tests for requirement validator."""

import pytest

from vibe_architect.engine.requirement.validator import RequirementValidator


class TestRequirementValidator:
    """Tests for RequirementValidator."""

    def test_validate_consistency_no_issues(self):
        validator = RequirementValidator()
        data = {
            "core_features": ["feature1", "feature2"],
            "timeline": {"mvp_deadline": "2026-09-01"},
        }
        issues = validator.validate_consistency(data)
        assert issues == []

    def test_validate_consistency_many_features_short_timeline(self):
        validator = RequirementValidator()
        data = {
            "core_features": [f"feature{i}" for i in range(15)],
            "timeline": {"mvp_deadline": "2026-06-01"},
        }
        issues = validator.validate_consistency(data)
        assert len(issues) > 0
        assert any("冲突" in issue for issue in issues)

    def test_validate_consistency_high_qps_without_distributed(self):
        validator = RequirementValidator()
        data = {
            "performance": {"expected_qps": 50000},
            "tech_constraints": ["Java"],
        }
        issues = validator.validate_consistency(data)
        assert len(issues) > 0
        assert any("QPS" in issue for issue in issues)

    def test_validate_consistency_high_qps_with_distributed(self):
        validator = RequirementValidator()
        data = {
            "performance": {"expected_qps": 50000},
            "tech_constraints": ["微服务架构"],
        }
        issues = validator.validate_consistency(data)
        # Should not flag since distributed arch is mentioned
        assert not any("QPS" in issue for issue in issues)

    def test_local_completeness_check(self):
        validator = RequirementValidator()
        result = validator._local_completeness_check(
            "business_goals: growth\ntarget_users: consumers\n"
            "core_features: auth\nperformance: 100 qps\ntech_constraints: cloud"
        )
        assert result["completeness_score"] == 1.0
        assert result["ready_for_solution"] is True

    def test_local_completeness_check_partial(self):
        validator = RequirementValidator()
        result = validator._local_completeness_check("business_goals: growth")
        assert result["completeness_score"] < 1.0
        assert result["ready_for_solution"] is False
