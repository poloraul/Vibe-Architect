"""Tests for question generator."""

import pytest

from vibe_architect.engine.requirement.questions import QuestionGenerator
from vibe_architect.models import Conversation, ConversationStatus
from vibe_architect.provider.base import BaseProvider, ChatResponse


class MockProvider(BaseProvider):
    def __init__(self, response_content: str = ""):
        self.response_content = response_content
        super().__init__(api_key="test-key")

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
        return ChatResponse(content=self.response_content, model="test-model")

    async def chat_stream(self, messages, model=None, temperature=0.7, max_tokens=None, **kwargs):
        yield self.response_content


class TestQuestionGenerator:
    """Tests for QuestionGenerator."""

    def test_generate_from_templates(self):
        gen = QuestionGenerator()
        questions = gen._generate_from_templates(
            ["business_goals", "target_users", "core_features"],
            max_questions=4,
        )
        assert len(questions) == 3
        assert any("业务" in q for q in questions)
        assert any("用户" in q for q in questions)

    def test_generate_from_templates_no_missing(self):
        gen = QuestionGenerator()
        questions = gen._generate_from_templates([], max_questions=4)
        # Falls back to default important dimensions
        assert len(questions) > 0
        assert len(questions) <= 4

    def test_generate_from_templates_limits(self):
        gen = QuestionGenerator()
        questions = gen._generate_from_templates(
            ["business_goals", "target_users", "core_features", "performance", "tech_constraints"],
            max_questions=3,
        )
        assert len(questions) <= 3

    @pytest.mark.asyncio
    async def test_generate_with_llm(self):
        response = "1. 系统的核心业务价值是什么？\n2. 主要用户是谁？\n3. 预期QPS是多少？"
        gen = QuestionGenerator(MockProvider(response_content=response))
        conversation = Conversation(status=ConversationStatus.GATHERING)
        conversation.context.extracted_info = {"project_name": "test"}

        questions = await gen.generate(conversation, max_questions=4)
        assert len(questions) == 3
        assert "业务" in questions[0]

    @pytest.mark.asyncio
    async def test_generate_fallback_on_error(self):
        gen = QuestionGenerator(None)  # No provider, forces template fallback
        conversation = Conversation(status=ConversationStatus.GATHERING)

        questions = await gen.generate(conversation, missing_dimensions=["core_features"])
        # Should fall back to templates
        assert len(questions) > 0

    def test_build_summary(self):
        gen = QuestionGenerator()
        conversation = Conversation(status=ConversationStatus.GATHERING)
        conversation.context.project_name = "电商系统"
        conversation.context.extracted_info = {"core_features": ["商品管理"]}

        summary = gen._build_summary(conversation)
        assert "电商系统" in summary
        assert "core_features" in summary
