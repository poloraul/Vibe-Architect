"""New command for starting a new conversation."""

import asyncio
import json
from typing import Optional

import typer
from rich.prompt import Confirm, Prompt

from vibe_architect.cli.ui import (
    console,
    create_progress,
    print_error,
    print_info,
    print_success,
    print_welcome,
    render_question_list,
    render_requirement_summary,
)
from vibe_architect.engine.conversation import ConversationManager
from vibe_architect.engine.requirement import (
    QuestionGenerator,
    RequirementParser,
    RequirementStructurer,
    RequirementValidator,
)
from vibe_architect.engine.solution import SolutionOrchestrator
from vibe_architect.models import ConversationStatus, Requirement, Role
from vibe_architect.provider import ChatMessage, ProviderFactory
from vibe_architect.templates import REQUIREMENT_PROMPTS, SYSTEM_PROMPTS

app = typer.Typer(name="new", help="Start a new requirements conversation")


async def run_conversation(skip_welcome: bool = False) -> None:
    """Run the interactive conversation loop."""
    if not skip_welcome:
        print_welcome()

    # Initialize components
    manager = ConversationManager()
    factory = ProviderFactory()

    # Create new conversation
    conversation = manager.create_conversation()
    console.print(f"\n[dim]Conversation ID: {conversation.id}[/dim]\n")

    # Transition to gathering state
    manager.update_status(conversation, ConversationStatus.GATHERING)

    # Add system message
    system_prompt = SYSTEM_PROMPTS.get("default", "")
    manager.add_message(conversation, Role.SYSTEM, system_prompt)

    # Welcome message
    console.print("[bold blue]Welcome![/bold blue] Please describe your project requirements.")
    console.print("[dim]Type your requirements, or 'quit' to exit.[/dim]\n")

    # Main conversation loop
    while True:
        try:
            # Get user input
            user_input = Prompt.ask("[bold green]You[/bold green]")

            if user_input.lower() in ["quit", "exit", "q"]:
                console.print("\n[dim]Saving conversation and exiting...[/dim]")
                break

            if not user_input.strip():
                continue

            # Add user message
            manager.add_message(conversation, Role.USER, user_input)

            # Process with LLM
            with create_progress() as progress:
                task = progress.add_task("Thinking...", total=None)

                try:
                    provider = factory.create_default()
                    messages = [
                        ChatMessage(role="system", content=SYSTEM_PROMPTS.get("requirement_analyzer", "")),
                    ] + [
                        ChatMessage(role=msg["role"], content=msg["content"])
                        for msg in manager.get_messages_for_llm(conversation)
                    ]

                    response = await provider.chat(messages, temperature=0.7)

                    # Extract information from response
                    try:
                        if "{" in response.content:
                            json_start = response.content.find("{")
                            json_end = response.content.rfind("}") + 1
                            json_str = response.content[json_start:json_end]
                            extractions = json.loads(json_str)
                            manager.update_context(conversation, extractions)
                    except json.JSONDecodeError:
                        pass

                    # Add assistant message
                    manager.add_message(conversation, Role.ASSISTANT, response.content)

                    progress.remove_task(task)

                except Exception as e:
                    progress.remove_task(task)
                    print_error(f"Failed to get response: {e}")
                    continue

            # Display response
            console.print(f"\n[bold blue]Assistant[/bold blue]: {response.content}\n")

            # Check if we should generate clarification questions
            if manager.should_generate_questions(conversation):
                manager.update_status(conversation, ConversationStatus.CLARIFYING)
                questions = await generate_smart_questions(conversation, manager, provider)
                if questions:
                    console.print(render_question_list(questions))
                    manager.update_status(conversation, ConversationStatus.GATHERING)

            # Check if ready for solution
            if manager.is_ready_for_solution(conversation):
                # Show requirement summary for confirmation
                requirement = build_requirement(conversation, manager)
                summary = render_requirement_summary(conversation.context.extracted_info)
                console.print(summary)

                completeness = manager.context_manager.calculate_completeness(conversation)
                clarity = manager.context_manager.calculate_clarity(conversation)
                console.print(f"\n[dim]Completeness: {completeness:.0%} | Clarity: {clarity:.0%}[/dim]")

                if Confirm.ask("\nRequirements seem complete. Generate solution?"):
                    manager.update_status(conversation, ConversationStatus.COMPLETED)
                    print_success("Starting solution generation...")

                    # Generate solution
                    await generate_solution(conversation, manager, requirement, provider)
                    break

        except KeyboardInterrupt:
            console.print("\n[dim]Interrupted. Saving conversation...[/dim]")
            break
        except Exception as e:
            print_error(f"Error: {e}")
            continue

    # Save final state
    console.print(f"\n[dim]Conversation saved: {conversation.id}[/dim]")


async def generate_smart_questions(
    conversation,
    manager: ConversationManager,
    provider,
) -> list[str]:
    """Generate clarification questions using the question generator engine."""
    question_gen = QuestionGenerator(provider)
    missing = manager.context_manager.get_missing_info(conversation)
    return await question_gen.generate(conversation, missing_dimensions=missing)


def build_requirement(conversation, manager: ConversationManager) -> Requirement:
    """Build a structured Requirement from conversation context."""
    structurer = RequirementStructurer()
    completeness = manager.context_manager.calculate_completeness(conversation)
    clarity = manager.context_manager.calculate_clarity(conversation)
    return structurer.structure(
        conversation.context.extracted_info,
        completeness_score=completeness,
        clarity_score=clarity,
    )


async def generate_solution(
    conversation,
    manager: ConversationManager,
    requirement: Requirement,
    provider,
) -> None:
    """Generate a complete technical solution and display progress."""
    manager.update_status(conversation, ConversationStatus.GENERATING)

    def on_progress(chapter: str, message: str) -> None:
        console.print(f"  {message}")

    console.print("\n[bold]Generating solution...[/bold]\n")

    orchestrator = SolutionOrchestrator(provider, on_progress=on_progress)
    solution = await orchestrator.generate(
        requirement=requirement,
        conversation_id=conversation.id,
    )

    # Update conversation status
    manager.update_status(conversation, ConversationStatus.OUTPUT)

    # Display results
    console.print(f"\n[bold green]Solution generated successfully![/bold green]")
    console.print(f"[dim]Generation time: {solution.generation_time:.1f}s[/dim]")
    console.print(f"[dim]Model: {solution.model_used}[/dim]")

    # Get saved path
    from vibe_architect.storage import SolutionStore
    store = SolutionStore()
    md_path = store.get_markdown_path(solution.id)
    if md_path:
        console.print(f"\n[bold]Solution saved to:[/bold] {md_path}")


@app.callback(invoke_without_command=True)
def main(
    ctx: typer.Context,
    skip_welcome: bool = typer.Option(False, "--skip-welcome", help="Skip welcome message"),
) -> None:
    """Start a new requirements conversation."""
    if ctx.invoked_subcommand is None:
        asyncio.run(run_conversation(skip_welcome))
