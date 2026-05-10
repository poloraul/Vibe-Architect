"""Tests for conversation store."""

import pytest
from datetime import datetime

from vibe_architect.models import Conversation, ConversationStatus
from vibe_architect.storage import ConversationStore


def test_save_and_load_conversation(temp_home):
    """Test saving and loading a conversation."""
    store = ConversationStore(temp_home / "conversations")

    # Create a conversation
    conv = Conversation(
        id="test-conv-001",
        status=ConversationStatus.GATHERING,
        created_at=datetime.now(),
        updated_at=datetime.now(),
    )
    conv.add_message("user", "Hello, I need help with a project.")

    # Save it
    store.save(conv)

    # Load it back
    loaded = store.load("test-conv-001")

    assert loaded is not None
    assert loaded.id == "test-conv-001"
    assert loaded.status == ConversationStatus.GATHERING
    assert len(loaded.messages) == 1
    assert loaded.messages[0].content == "Hello, I need help with a project."


def test_list_conversations(temp_home):
    """Test listing conversations."""
    store = ConversationStore(temp_home / "conversations")

    # Create multiple conversations
    for i in range(3):
        conv = Conversation(
            id=f"test-conv-{i:03d}",
            status=ConversationStatus.GATHERING,
        )
        conv.context.project_name = f"Project {i}"
        store.save(conv)

    # List them
    conversations = store.list_all()

    assert len(conversations) == 3


def test_delete_conversation(temp_home):
    """Test deleting a conversation."""
    store = ConversationStore(temp_home / "conversations")

    # Create and save
    conv = Conversation(id="test-conv-delete")
    store.save(conv)

    # Verify it exists
    assert store.load("test-conv-delete") is not None

    # Delete it
    result = store.delete("test-conv-delete")

    assert result is True
    assert store.load("test-conv-delete") is None


def test_load_nonexistent(temp_home):
    """Test loading a nonexistent conversation."""
    store = ConversationStore(temp_home / "conversations")

    assert store.load("nonexistent-id") is None
