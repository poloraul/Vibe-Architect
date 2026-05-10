"""Config command for managing provider settings."""

from typing import Optional

import typer
from rich.prompt import Prompt

from vibe_architect.cli.ui import console, print_error, print_success, print_table
from vibe_architect.provider import ProviderConfig, ProviderType

app = typer.Typer(name="config", help="Configure LLM providers")


@app.command("set-key")
def set_api_key(
    provider: str = typer.Argument(..., help="Provider name (openai, anthropic, openrouter)"),
    api_key: Optional[str] = typer.Argument(None, help="API key (will prompt if not provided)"),
) -> None:
    """Set API key for a provider."""
    try:
        provider_type = ProviderType(provider.lower())
    except ValueError:
        print_error(f"Unknown provider: {provider}")
        console.print("Available providers: openai, anthropic, openrouter")
        raise typer.Exit(1)

    if not api_key:
        api_key = Prompt.ask(f"Enter API key for {provider_type.value}", password=True)

    if not api_key:
        print_error("API key cannot be empty")
        raise typer.Exit(1)

    config = ProviderConfig()
    config.set_api_key(provider_type, api_key)
    print_success(f"API key saved for {provider_type.value}")


@app.command("set-model")
def set_default_model(
    provider: str = typer.Argument(..., help="Provider name"),
    model: str = typer.Argument(..., help="Default model name"),
) -> None:
    """Set default model for a provider."""
    try:
        provider_type = ProviderType(provider.lower())
    except ValueError:
        print_error(f"Unknown provider: {provider}")
        raise typer.Exit(1)

    config = ProviderConfig()
    config.set_default_model(provider_type, model)
    print_success(f"Default model for {provider_type.value} set to: {model}")


@app.command("set-default")
def set_default_provider(
    provider: str = typer.Argument(..., help="Provider to set as default"),
) -> None:
    """Set the default provider."""
    try:
        provider_type = ProviderType(provider.lower())
    except ValueError:
        print_error(f"Unknown provider: {provider}")
        raise typer.Exit(1)

    config = ProviderConfig()
    config.set_default_provider(provider_type)
    print_success(f"Default provider set to: {provider_type.value}")


@app.command("set-url")
def set_base_url(
    provider: str = typer.Argument(..., help="Provider name"),
    base_url: str = typer.Argument(..., help="Base URL for the provider"),
) -> None:
    """Set base URL for a provider (for custom endpoints like Baidu Qianfan)."""
    try:
        provider_type = ProviderType(provider.lower())
    except ValueError:
        print_error(f"Unknown provider: {provider}")
        raise typer.Exit(1)

    config = ProviderConfig()
    config.set_base_url(provider_type, base_url)
    print_success(f"Base URL for {provider_type.value} set to: {base_url}")


@app.command("list")
def list_config() -> None:
    """List current configuration."""
    config = ProviderConfig()

    rows = []
    for provider in ProviderType:
        has_key = "✓" if config.get_api_key(provider) else "✗"
        default_model = config.get_default_model(provider) or "-"
        base_url = config.get_base_url(provider) or "-"
        # Truncate long URLs
        if len(base_url) > 30:
            base_url = base_url[:27] + "..."
        rows.append([provider.value, has_key, default_model, base_url])

    print_table("Provider Configuration", ["Provider", "API Key", "Default Model", "Base URL"], rows)

    default = config.get_default_provider()
    if default:
        console.print(f"\nDefault provider: [bold]{default.value}[/bold]")


@app.command("show")
def show_config() -> None:
    """Show full configuration."""
    config = ProviderConfig()
    all_config = config.get_all()

    if not all_config:
        console.print("[dim]No configuration found[/dim]")
        return

    import yaml

    console.print(yaml.dump(all_config, default_flow_style=False))


@app.command("clear")
def clear_config(
    force: bool = typer.Option(False, "--force", "-f", help="Skip confirmation"),
) -> None:
    """Clear all configuration."""
    if not force:
        from rich.prompt import Confirm

        if not Confirm.ask("Clear all configuration?"):
            console.print("Cancelled")
            raise typer.Exit(0)

    config = ProviderConfig()
    config.clear()
    print_success("Configuration cleared")
