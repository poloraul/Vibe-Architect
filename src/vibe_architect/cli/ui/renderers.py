from __future__ import annotations
"""Renderers for CLI output."""

from datetime import datetime

from rich.console import Console
from rich.panel import Panel
from rich.table import Table
from rich.text import Text

from vibe_architect.models import Conversation, ConversationStatus

console = Console()


def render_conversation_summary(conversation: Conversation) -> str:
    """Render a conversation summary for display."""
    lines = []
    lines.append(f"[bold]Conversation:[/bold] {conversation.id}")
    lines.append(f"[dim]Status:[/dim] {conversation.status.value}")
    lines.append(f"[dim]Messages:[/dim] {len(conversation.messages)}")

    if conversation.context.project_name:
        lines.append(f"[dim]Project:[/dim] {conversation.context.project_name}")

    if conversation.context.extracted_info:
        lines.append(f"[dim]Info collected:[/dim] {len(conversation.context.extracted_info)} items")

    return "\n".join(lines)


def render_conversation_list(conversations: list[dict]) -> Table:
    """Render a list of conversations as a table."""
    table = Table(title="Recent Conversations", show_header=True, header_style="bold blue")

    table.add_column("ID", style="dim")
    table.add_column("Project", style="green")
    table.add_column("Status", style="yellow")
    table.add_column("Messages", justify="right")
    table.add_column("Updated", style="dim")

    for conv in conversations:
        status_style = {
            "init": "dim",
            "gathering": "blue",
            "completed": "green",
            "generating": "yellow",
            "output": "bold green",
        }.get(conv.get("status", ""), "white")

        table.add_row(
            conv.get("id", "")[:20],
            conv.get("project_name") or "-",
            f"[{status_style}]{conv.get('status', '')}[/{status_style}]",
            str(conv.get("message_count", 0)),
            format_datetime(conv.get("updated_at")),
        )

    return table


def render_status_badge(status: ConversationStatus) -> Text:
    """Render a status badge."""
    colors = {
        ConversationStatus.INIT: "dim",
        ConversationStatus.GATHERING: "blue",
        ConversationStatus.CLARIFYING: "yellow",
        ConversationStatus.CONFIRMING: "cyan",
        ConversationStatus.ANALYZING: "magenta",
        ConversationStatus.COMPLETED: "green",
        ConversationStatus.GENERATING: "yellow",
        ConversationStatus.OUTPUT: "bold green",
    }
    color = colors.get(status, "white")
    return Text(status.value.upper(), style=f"bold {color}")


def render_question_list(questions: list[str]) -> Panel:
    """Render a list of clarification questions."""
    content = []
    for i, question in enumerate(questions, 1):
        content.append(f"[bold]{i}.[/bold] {question}")

    return Panel(
        "\n\n".join(content),
        title="[bold yellow]Questions[/bold yellow]",
        border_style="yellow",
        padding=(1, 2),
    )


def render_requirement_summary(requirement_data: dict) -> Panel:
    """Render a requirement summary for confirmation."""
    lines = []

    if requirement_data.get("project_name"):
        lines.append(f"[bold]Project:[/bold] {requirement_data['project_name']}")

    if requirement_data.get("project_type"):
        lines.append(f"[bold]Type:[/bold] {requirement_data['project_type']}")

    if requirement_data.get("description"):
        lines.append(f"\n[bold]Description:[/bold]\n{requirement_data['description']}")

    if requirement_data.get("business_goals"):
        lines.append("\n[bold]Business Goals:[/bold]")
        for goal in requirement_data["business_goals"]:
            lines.append(f"  • {goal}")

    if requirement_data.get("core_features"):
        lines.append("\n[bold]Core Features:[/bold]")
        for feature in requirement_data["core_features"]:
            lines.append(f"  • {feature}")

    return Panel(
        "\n".join(lines),
        title="[bold blue]Requirement Summary[/bold blue]",
        border_style="blue",
        padding=(1, 2),
    )


def format_datetime(dt_str: str | None) -> str:
    """Format datetime string for display."""
    if not dt_str:
        return "-"
    try:
        # Handle ISO format
        if "T" in dt_str:
            dt = datetime.fromisoformat(dt_str.replace("Z", "+00:00"))
            return dt.strftime("%Y-%m-%d %H:%M")
        return dt_str
    except (ValueError, TypeError):
        return dt_str
