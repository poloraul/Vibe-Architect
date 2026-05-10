from __future__ import annotations
"""Conversation model and related types."""

from datetime import datetime
from enum import Enum
from typing import Any
from uuid import uuid4

from pydantic import BaseModel, Field

from vibe_architect.models.message import Message


class ConversationStatus(str, Enum):
    """Conversation state machine states."""

    INIT = "init"
    GATHERING = "gathering"
    CLARIFYING = "clarifying"
    CONFIRMING = "confirming"
    ANALYZING = "analyzing"
    COMPLETED = "completed"
    GENERATING = "generating"
    OUTPUT = "output"


class ConversationContext(BaseModel):
    """Context information for a conversation."""

    project_name: str | None = None
    project_type: str | None = None
    extracted_info: dict[str, Any] = Field(default_factory=dict)
    pending_questions: list[str] = Field(default_factory=list)
    completeness_score: float = 0.0
    clarity_score: float = 0.0


class Conversation(BaseModel):
    """A conversation session."""

    id: str = Field(default_factory=lambda: str(uuid4()))
    created_at: datetime = Field(default_factory=datetime.now)
    updated_at: datetime = Field(default_factory=datetime.now)
    status: ConversationStatus = ConversationStatus.INIT
    messages: list[Message] = Field(default_factory=list)
    context: ConversationContext = Field(default_factory=ConversationContext)
    requirement_id: str | None = None
    solution_id: str | None = None

    def add_message(self, role: str, content: str, metadata: dict[str, Any] | None = None) -> Message:
        """Add a message to the conversation."""
        from vibe_architect.models.message import Role

        message = Message(
            role=Role(role),
            content=content,
            metadata=metadata or {},
        )
        self.messages.append(message)
        self.updated_at = datetime.now()
        return message

    def get_messages_for_api(self) -> list[dict[str, str]]:
        """Get messages in API format for LLM providers."""
        return [msg.to_api_format() for msg in self.messages]

    def update_status(self, new_status: ConversationStatus) -> None:
        """Update conversation status."""
        self.status = new_status
        self.updated_at = datetime.now()
