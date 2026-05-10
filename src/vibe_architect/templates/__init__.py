"""Templates package."""

from pathlib import Path

import yaml


def get_template_path() -> Path:
    """Get the templates directory path."""
    return Path(__file__).parent


def load_template(filename: str) -> dict:
    """Load a YAML template file."""
    template_path = get_template_path() / filename
    with open(template_path) as f:
        return yaml.safe_load(f)


def get_prompt(template_file: str, prompt_name: str) -> str:
    """Get a specific prompt from a template file."""
    templates = load_template(template_file)
    return templates.get(prompt_name, "")


# Pre-loaded prompts
SYSTEM_PROMPTS = load_template("system_prompts.yaml")
REQUIREMENT_PROMPTS = load_template("requirement_prompts.yaml")
ARCHITECTURE_PROMPTS = load_template("architecture_prompts.yaml")

__all__ = [
    "get_template_path",
    "load_template",
    "get_prompt",
    "SYSTEM_PROMPTS",
    "REQUIREMENT_PROMPTS",
    "ARCHITECTURE_PROMPTS",
]
