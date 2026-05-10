from __future__ import annotations
"""Console utilities for CLI output."""

from rich.console import Console
from rich.markdown import Markdown
from rich.panel import Panel
from rich.progress import Progress, SpinnerColumn, TextColumn, TimeElapsedColumn
from rich.prompt import Prompt
from rich.syntax import Syntax
from rich.table import Table
from rich.text import Text

# Global console instance
console = Console()


def print_welcome() -> None:
    """Print welcome message."""
    welcome_text = Text()
    welcome_text.append("Vibe Architect", style="bold blue")
    welcome_text.append(" v0.1.0\n", style="dim")
    welcome_text.append("Transform business requirements into technical solutions", style="italic")

    panel = Panel(
        welcome_text,
        border_style="blue",
        padding=(1, 2),
    )
    console.print(panel)


def print_error(message: str) -> None:
    """Print an error message."""
    console.print(f"[bold red]Error:[/bold red] {message}")


def print_success(message: str) -> None:
    """Print a success message."""
    console.print(f"[bold green]✓[/bold green] {message}")


def print_info(message: str) -> None:
    """Print an info message."""
    console.print(f"[blue]ℹ[/blue] {message}")


def print_warning(message: str) -> None:
    """Print a warning message."""
    console.print(f"[bold yellow]⚠[/bold yellow] {message}")


def print_markdown(content: str) -> None:
    """Print markdown content."""
    md = Markdown(content)
    console.print(md)


def print_code(code: str, language: str = "python") -> None:
    """Print code with syntax highlighting."""
    syntax = Syntax(code, language, theme="monokai", line_numbers=True)
    console.print(syntax)


def print_table(
    title: str,
    headers: list[str],
    rows: list[list[str]],
) -> None:
    """Print a table."""
    table = Table(title=title, show_header=True, header_style="bold blue")
    for header in headers:
        table.add_column(header)
    for row in rows:
        table.add_row(*row)
    console.print(table)


def create_progress() -> Progress:
    """Create a progress bar."""
    return Progress(
        SpinnerColumn(),
        TextColumn("[progress.description]{task.description}"),
        TimeElapsedColumn(),
        console=console,
    )


def prompt(text: str, default: str | None = None) -> str:
    """Prompt user for input."""
    return Prompt.ask(text, default=default)


def confirm(text: str, default: bool = False) -> bool:
    """Prompt user for confirmation."""
    from rich.prompt import Confirm

    return Confirm.ask(text, default=default)


def stream_text(text: str, delay: float = 0.01) -> None:
    """Stream text character by character."""
    import time

    for char in text:
        console.print(char, end="", style="green")
        time.sleep(delay)
    console.print()  # New line at end
