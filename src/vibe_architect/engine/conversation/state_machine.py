"""Conversation state machine."""

from typing import Callable

from vibe_architect.models import ConversationStatus
from vibe_architect.utils import get_logger

logger = get_logger()


class StateMachine:
    """Manages conversation state transitions."""

    # Valid state transitions
    TRANSITIONS: dict[ConversationStatus, list[ConversationStatus]] = {
        ConversationStatus.INIT: [
            ConversationStatus.GATHERING,
        ],
        ConversationStatus.GATHERING: [
            ConversationStatus.CLARIFYING,
            ConversationStatus.CONFIRMING,
            ConversationStatus.ANALYZING,
        ],
        ConversationStatus.CLARIFYING: [
            ConversationStatus.GATHERING,
            ConversationStatus.CONFIRMING,
        ],
        ConversationStatus.CONFIRMING: [
            ConversationStatus.GATHERING,  # User wants to add more
            ConversationStatus.ANALYZING,
        ],
        ConversationStatus.ANALYZING: [
            ConversationStatus.COMPLETED,
            ConversationStatus.GATHERING,  # Need more info
        ],
        ConversationStatus.COMPLETED: [
            ConversationStatus.GENERATING,
        ],
        ConversationStatus.GENERATING: [
            ConversationStatus.OUTPUT,
        ],
        ConversationStatus.OUTPUT: [],  # Terminal state
    }

    def __init__(self):
        """Initialize state machine."""
        self._transition_handlers: dict[
            tuple[ConversationStatus, ConversationStatus],
            list[Callable],
        ] = {}

    def can_transition(
        self, current: ConversationStatus, target: ConversationStatus
    ) -> bool:
        """Check if transition is valid."""
        return target in self.TRANSITIONS.get(current, [])

    def transition(
        self, current: ConversationStatus, target: ConversationStatus
    ) -> ConversationStatus:
        """Attempt to transition to a new state."""
        if not self.can_transition(current, target):
            logger.warning(f"Invalid transition: {current} -> {target}")
            raise InvalidTransitionError(
                f"Cannot transition from {current.value} to {target.value}"
            )

        # Execute transition handlers
        key = (current, target)
        for handler in self._transition_handlers.get(key, []):
            handler()

        logger.info(f"State transition: {current.value} -> {target.value}")
        return target

    def register_handler(
        self,
        from_state: ConversationStatus,
        to_state: ConversationStatus,
        handler: Callable,
    ) -> None:
        """Register a handler for a specific transition."""
        key = (from_state, to_state)
        if key not in self._transition_handlers:
            self._transition_handlers[key] = []
        self._transition_handlers[key].append(handler)

    def get_valid_transitions(self, current: ConversationStatus) -> list[ConversationStatus]:
        """Get all valid transitions from current state."""
        return self.TRANSITIONS.get(current, [])

    def is_terminal(self, state: ConversationStatus) -> bool:
        """Check if state is terminal (no further transitions)."""
        return len(self.TRANSITIONS.get(state, [])) == 0


class InvalidTransitionError(Exception):
    """Raised when an invalid state transition is attempted."""
    pass
