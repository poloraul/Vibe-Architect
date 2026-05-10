from __future__ import annotations
"""Conversation storage."""

import json
from datetime import datetime
from pathlib import Path
from typing import Any

from vibe_architect.models import Conversation
from vibe_architect.utils import generate_id, get_conversations_dir


class ConversationStore:
    """Manage conversation storage."""

    def __init__(self, storage_dir: Path | None = None):
        """Initialize conversation store."""
        self.storage_dir = storage_dir or get_conversations_dir()
        self.storage_dir.mkdir(parents=True, exist_ok=True)

    def _get_file_path(self, conversation_id: str) -> Path:
        """Get file path for a conversation."""
        return self.storage_dir / f"{conversation_id}.json"

    def save(self, conversation: Conversation) -> None:
        """Save a conversation to storage."""
        file_path = self._get_file_path(conversation.id)
        with open(file_path, "w") as f:
            json.dump(conversation.model_dump(mode="json"), f, indent=2, default=str)

    def load(self, conversation_id: str) -> Conversation | None:
        """Load a conversation from storage."""
        file_path = self._get_file_path(conversation_id)
        if not file_path.exists():
            return None
        with open(file_path) as f:
            data = json.load(f)
        return Conversation.model_validate(data)

    def delete(self, conversation_id: str) -> bool:
        """Delete a conversation from storage."""
        file_path = self._get_file_path(conversation_id)
        if file_path.exists():
            file_path.unlink()
            return True
        return False

    def list_all(self, limit: int = 50) -> list[dict[str, Any]]:
        """List all conversations with basic info."""
        conversations = []
        for file_path in sorted(self.storage_dir.glob("*.json"), reverse=True):
            if len(conversations) >= limit:
                break
            try:
                with open(file_path) as f:
                    data = json.load(f)
                conversations.append(
                    {
                        "id": data.get("id"),
                        "created_at": data.get("created_at"),
                        "updated_at": data.get("updated_at"),
                        "status": data.get("status"),
                        "project_name": data.get("context", {}).get("project_name"),
                        "message_count": len(data.get("messages", [])),
                    }
                )
            except (json.JSONDecodeError, KeyError):
                continue
        return conversations

    def search(self, query: str) -> list[dict[str, Any]]:
        """Search conversations by content."""
        results = []
        query_lower = query.lower()
        for file_path in self.storage_dir.glob("*.json"):
            try:
                with open(file_path) as f:
                    data = json.load(f)
                # Search in messages
                for msg in data.get("messages", []):
                    if query_lower in msg.get("content", "").lower():
                        results.append(
                            {
                                "id": data.get("id"),
                                "created_at": data.get("created_at"),
                                "project_name": data.get("context", {}).get("project_name"),
                                "matched_message": msg.get("content", "")[:100],
                            }
                        )
                        break
            except (json.JSONDecodeError, KeyError):
                continue
        return results

    def get_recent(self, count: int = 5) -> list[Conversation]:
        """Get recent conversations."""
        recent = []
        for file_path in sorted(self.storage_dir.glob("*.json"), reverse=True):
            if len(recent) >= count:
                break
            try:
                with open(file_path) as f:
                    data = json.load(f)
                recent.append(Conversation.model_validate(data))
            except (json.JSONDecodeError, Exception):
                continue
        return recent
