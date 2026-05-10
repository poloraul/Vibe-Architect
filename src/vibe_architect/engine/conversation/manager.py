from __future__ import annotations
"""Conversation manager for handling conversation lifecycle."""

from typing import Any

from vibe_architect.models import Conversation, ConversationStatus, Message, Role
from vibe_architect.storage import ConversationStore
from vibe_architect.utils import generate_id, get_logger

from .context import ContextManager
from .state_machine import InvalidTransitionError, StateMachine

logger = get_logger()


class ConversationManager:
    """Manages conversation lifecycle and state."""

    def __init__(self, store: ConversationStore | None = None):
        """Initialize conversation manager."""
        self.store = store or ConversationStore()
        self.state_machine = StateMachine()
        self.context_manager = ContextManager()
        self._current_conversation: Conversation | None = None

    def create_conversation(self) -> Conversation:
        """Create a new conversation."""
        conversation = Conversation(
            id=generate_id("conv"),
            status=ConversationStatus.INIT,
        )
        self.store.save(conversation)
        self._current_conversation = conversation
        logger.info(f"Created conversation: {conversation.id}")
        return conversation

    def get_conversation(self, conversation_id: str) -> Conversation | None:
        """Get a conversation by ID."""
        return self.store.load(conversation_id)

    def get_current_conversation(self) -> Conversation | None:
        """Get the current active conversation."""
        return self._current_conversation

    def set_current_conversation(self, conversation_id: str) -> Conversation | None:
        """Set the current active conversation."""
        conversation = self.get_conversation(conversation_id)
        if conversation:
            self._current_conversation = conversation
        return conversation

    def add_message(
        self,
        conversation: Conversation,
        role: Role | str,
        content: str,
        metadata: dict[str, Any] | None = None,
    ) -> Message:
        """Add a message to the conversation."""
        if isinstance(role, str):
            role = Role(role)

        message = conversation.add_message(role.value, content, metadata)
        self.store.save(conversation)
        logger.debug(f"Added {role.value} message to conversation {conversation.id}")
        return message

    def update_status(
        self, conversation: Conversation, new_status: ConversationStatus
    ) -> bool:
        """Update conversation status with validation."""
        try:
            self.state_machine.transition(conversation.status, new_status)
            conversation.update_status(new_status)
            self.store.save(conversation)
            return True
        except InvalidTransitionError as e:
            logger.error(f"Failed to update status: {e}")
            return False

    def update_context(
        self, conversation: Conversation, extractions: dict[str, Any]
    ) -> None:
        """Update conversation context with extracted information."""
        self.context_manager.update_context(conversation, extractions)
        self.store.save(conversation)

    def get_messages_for_llm(self, conversation: Conversation) -> list[dict[str, str]]:
        """Get messages formatted for LLM API."""
        return conversation.get_messages_for_api()

    def should_generate_questions(self, conversation: Conversation) -> bool:
        """Determine if clarification questions should be generated."""
        completeness = self.context_manager.calculate_completeness(conversation)
        return completeness < 0.7 and conversation.status == ConversationStatus.GATHERING

    def is_ready_for_solution(self, conversation: Conversation) -> bool:
        """Check if conversation is ready for solution generation."""
        completeness = self.context_manager.calculate_completeness(conversation)
        clarity = self.context_manager.calculate_clarity(conversation)
        return completeness >= 0.7 and clarity >= 0.6

    def get_context_summary(self, conversation: Conversation) -> str:
        """Get a summary of the conversation context."""
        return self.context_manager.get_context_summary(conversation)

    def list_conversations(self, limit: int = 20) -> list[dict[str, Any]]:
        """List recent conversations."""
        return self.store.list_all(limit)

    def delete_conversation(self, conversation_id: str) -> bool:
        """Delete a conversation."""
        if self._current_conversation and self._current_conversation.id == conversation_id:
            self._current_conversation = None
        return self.store.delete(conversation_id)
