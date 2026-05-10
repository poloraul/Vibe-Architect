"""Export command for exporting solutions."""

from pathlib import Path
from typing import Optional

import typer
import yaml

from vibe_architect.cli.ui import console, print_error, print_success
from vibe_architect.storage import SolutionStore

app = typer.Typer(name="export", help="Export solutions")


@app.callback(invoke_without_command=True)
def main(
    solution_id: Optional[str] = typer.Argument(None, help="Solution ID to export"),
    output: Optional[Path] = typer.Option(
        None, "--output", "-o", help="Output file path"
    ),
    format: str = typer.Option("markdown", "--format", "-f", help="Output format (markdown, json)"),
) -> None:
    """Export a solution to a file."""
    store = SolutionStore()

    if not solution_id:
        # List available solutions
        solutions = store.list_all()
        if not solutions:
            console.print("[dim]No solutions found[/dim]")
            return

        console.print("\n[bold]Available solutions:[/bold]")
        for sol in solutions:
            console.print(f"  {sol.get('id')} - {sol.get('model_used', 'unknown')}")

        console.print("\nUsage: [bold]vibe export <solution-id>[/bold]")
        return

    solution = store.load(solution_id)
    if not solution:
        print_error(f"Solution not found: {solution_id}")
        raise typer.Exit(1)

    # Determine output path
    if not output:
        output = Path(f"{solution_id}.{format}")

    # Export based on format
    if format == "markdown":
        md_path = store.get_markdown_path(solution_id)
        if md_path:
            import shutil

            shutil.copy(md_path, output)
            print_success(f"Exported to: {output}")
        else:
            # Generate markdown
            output.write_text(solution.to_markdown())
            print_success(f"Exported to: {output}")

    elif format == "json":
        import json

        output.write_text(json.dumps(solution.model_dump(mode="json"), indent=2, default=str))
        print_success(f"Exported to: {output}")

    else:
        print_error(f"Unknown format: {format}")
        console.print("Available formats: markdown, json")
        raise typer.Exit(1)


@app.command("list")
def list_solutions(
    limit: int = typer.Option(20, "--limit", "-n", help="Number of solutions to show"),
) -> None:
    """List all solutions."""
    store = SolutionStore()
    solutions = store.list_all(limit)

    if not solutions:
        console.print("[dim]No solutions found[/dim]")
        return

    console.print("\n[bold]Solutions:[/bold]\n")
    for sol in solutions:
        console.print(f"  [bold]{sol.get('id')}[/bold]")
        console.print(f"    Model: {sol.get('model_used', 'unknown')}")
        console.print(f"    Created: {sol.get('created_at', 'unknown')}")
        console.print()


@app.command("show")
def show_solution(
    solution_id: str = typer.Argument(..., help="Solution ID to show"),
) -> None:
    """Show a solution's content."""
    store = SolutionStore()
    solution = store.load(solution_id)

    if not solution:
        print_error(f"Solution not found: {solution_id}")
        raise typer.Exit(1)

    # Show the markdown content
    md_path = store.get_markdown_path(solution_id)
    if md_path and md_path.exists():
        console.print(md_path.read_text())
    else:
        console.print(solution.to_markdown())
