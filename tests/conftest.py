"""Pytest configuration."""

import pytest


@pytest.fixture
def temp_home(tmp_path):
    """Create a temporary home directory for tests."""
    import os

    home = tmp_path / ".vibe-architect"
    home.mkdir(parents=True, exist_ok=True)

    # Patch the get_home_dir function
    import vibe_architect.utils.helpers as helpers

    original = helpers.get_home_dir
    helpers.get_home_dir = lambda: home

    yield home

    # Restore
    helpers.get_home_dir = original
