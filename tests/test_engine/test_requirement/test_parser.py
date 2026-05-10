"""Tests for requirement parser."""

import json

import pytest

from vibe_architect.engine.requirement.parser import RequirementParser
from vibe_architect.models import Conversation, ConversationStatus, Role
from vibe_architect.provider.base import BaseProvider, ChatResponse


class MockProvider(BaseProvider):
    """Mock LLM provider for testing."""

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


class TestRequirementParser:
    """Tests for RequirementParser."""

    def test_parse_json_response_direct(self):
        parser = RequirementParser(MockProvider())
        data = parser._parse_json_response('{"project_name": "test", "business_goals": ["goal1"]}')
        assert data["project_name"] == "test"
        assert data["business_goals"] == ["goal1"]

    def test_parse_json_response_with_markdown(self):
        parser = RequirementParser(MockProvider())
        content = 'Here is the result:\n```json\n{"project_name": "test"}\n```'
        data = parser._parse_json_response(content)
        assert data["project_name"] == "test"

    def test_parse_json_response_embedded(self):
        parser = RequirementParser(MockProvider())
        content = 'Some text {"project_name": "test", "core_features": ["f1"]} more text'
        data = parser._parse_json_response(content)
        assert data["project_name"] == "test"

    def test_parse_json_response_empty(self):
        parser = RequirementParser(MockProvider())
        assert parser._parse_json_response("") == {}
        assert parser._parse_json_response("no json here") == {}

    @pytest.mark.asyncio
    async def test_extract_info(self):
        json_response = json.dumps({
            "project_name": "电商系统",
            "project_type": "new",
            "business_goals": ["在线销售"],
            "core_features": ["商品管理", "订单管理"],
        })
        parser = RequirementParser(MockProvider(response_content=json_response))
        conversation = Conversation(status=ConversationStatus.GATHERING)
        conversation.add_message(Role.USER, "我们需要一个电商系统")

        result = await parser.extract_info(conversation)
        assert result["project_name"] == "电商系统"
        assert "商品管理" in result["core_features"]

    @pytest.mark.asyncio
    async def test_extract_from_text(self):
        json_response = json.dumps({"project_name": "Test", "description": "A test project"})
        parser = RequirementParser(MockProvider(response_content=json_response))

        result = await parser.extract_from_text("Build a test project")
        assert result["project_name"] == "Test"

    def test_build_messages(self):
        parser = RequirementParser(MockProvider())
        conversation = Conversation(status=ConversationStatus.GATHERING)
        conversation.add_message(Role.USER, "Hello")
        conversation.add_message(Role.ASSISTANT, "Hi")

        messages = parser._build_messages(conversation)
        assert len(messages) == 2  # system + user (with prompt)
        assert messages[0].role == "system"
        assert messages[1].role == "user"
