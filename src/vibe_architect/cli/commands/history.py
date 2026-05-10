"""History command for viewing past conversations."""

from typing import Optional

import typer

from vibe_architect.cli.ui import console, print_error, render_conversation_list
from vibe_architect.storage import ConversationStore

app = typer.Typer(name="history", help="View conversation history")


@app.callback(invoke_without_command=True)
def main(
    limit: int = typer.Option(20, "--limit", "-n", help="Number of conversations to show"),
    search: Optional[str] = typer.Option(None, "--search", "-s", help="Search in conversations"),
) -> None:
    """Show conversation history."""
    store = ConversationStore()

    if search:
        results = store.search(search)
        if not results:
            console.print("[dim]No matching conversations found[/dim]")
            return

        console.print(f"\n[bold]Search results for '{search}':[/bold]\n")
        for result in results[:limit]:
            console.print(f"  [bold]{result.get('id', '')}[/bold]")
            if result.get("project_name"):
                console.print(f"    Project: {result['project_name']}")
            if result.get("matched_message"):
                console.print(f"    Match: {result['matched_message'][:100]}...")
            console.print()
    else:
        conversations = store.list_all(limit)
        if not conversations:
            console.print("[dim]No conversations found[/dim]")
            console.print("\nStart a new conversation with: [bold]vibe new[/bold]")
            return

        console.print(render_conversation_list(conversations))


@app.command("show")
def show_conversation(
    conversation_id: str = typer.Argument(..., help="Conversation ID to show"),
) -> None:
    """Show details of a specific conversation."""
    store = ConversationStore()
    conversation = store.load(conversation_id)

    if not conversation:
        print_error(f"Conversation not found: {conversation_id}")
        raise typer.Exit(1)

    console.print(f"\n[bold]Conversation: {conversation.id}[/bold]")
    console.print(f"[dim]Status: {conversation.status.value}[/dim]")
    console.print(f"[dim]Created: {conversation.created_at}[/dim]")
    console.print(f"[dim]Messages: {len(conversation.messages)}[/dim]")

    if conversation.context.project_name:
        console.print(f"[dim]Project: {conversation.context.project_name}[/dim]")

    console.print("\n[bold]Messages:[/bold]")
    for msg in conversation.messages:
        role_style = "green" if msg.role.value == "user" else "blue"
        console.print(f"\n[bold {role_style}]{msg.role.value.upper()}:[/bold {role_style}]")
        # Truncate long messages
        content = msg.content[:500] + "..." if len(msg.content) > 500 else msg.content
        console.print(content)


@app.command("delete")
def delete_conversation(
    conversation_id: str = typer.Argument(..., help="Conversation ID to delete"),
    force: bool = typer.Option(False, "--force", "-f", help="Skip confirmation"),
) -> None:
    """Delete a conversation."""
    store = ConversationStore()

    if not force:
        from rich.prompt import Confirm

        if not Confirm.ask(f"Delete conversation {conversation_id}?"):
            console.print("Cancelled")
            raise typer.Exit(0)

    if store.delete(conversation_id):
        console.print(f"[green]Deleted conversation: {conversation_id}[/green]")
    else:
        print_error(f"Conversation not found: {conversation_id}")
        raise typer.Exit(1)


@app.command("clear")
def clear_history(
    force: bool = typer.Option(False, "--force", "-f", help="Skip confirmation"),
) -> None:
    """Clear all conversation history."""
    store = ConversationStore()
    conversations = store.list_all(1000)

    if not conversations:
        console.print("[dim]No conversations to clear[/dim]")
        return

    if not force:
        from rich.prompt import Confirm

        if not Confirm.ask(f"Delete all {len(conversations)} conversations?"):
            console.print("Cancelled")
            raise typer.Exit(0)

    for conv in conversations:
        store.delete(conv["id"])

    console.print(f"[green]Cleared {len(conversations)} conversations[/green]")
