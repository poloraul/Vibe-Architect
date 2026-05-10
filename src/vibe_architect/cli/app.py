"""Main CLI application."""

import typer
from rich import print as rprint

from vibe_architect import __version__
from vibe_architect.cli.commands import config_app, export_app, history_app, new_app
from vibe_architect.cli.ui import print_welcome

app = typer.Typer(
    name="vibe",
    help="Transform business requirements into technical solutions",
    add_completion=False,
)

# Add subcommands
app.add_typer(new_app, name="new")
app.add_typer(history_app, name="history")
app.add_typer(config_app, name="config")
app.add_typer(export_app, name="export")


@app.callback(invoke_without_command=True)
def main(
    version: bool = typer.Option(
        False, "--version", "-v", help="Show version and exit"
    ),
) -> None:
    """Vibe Architect - Transform business requirements into technical solutions."""
    if version:
        rprint(f"Vibe Architect v{__version__}")
        raise typer.Exit()


@app.command()
def info() -> None:
    """Show system information."""
    from vibe_architect.utils import get_home_dir

    print_welcome()
    rprint(f"\n[bold]Version:[/bold] {__version__}")
    rprint(f"[bold]Data directory:[/bold] {get_home_dir()}")

    # Check configuration
    from vibe_architect.provider import ProviderConfig

    config = ProviderConfig()
    providers = config.get_all_configured_providers()

    if providers:
        rprint(f"[bold]Configured providers:[/bold] {', '.join(p.value for p in providers)}")
    else:
        rprint("[bold]Configured providers:[/bold] [dim]None - run 'vibe config set-key <provider>'[/dim]")

    default = config.get_default_provider()
    if default:
        rprint(f"[bold]Default provider:[/bold] {default.value}")


if __name__ == "__main__":
    app()
