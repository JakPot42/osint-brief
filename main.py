import os
import sys
from pathlib import Path


def _load_dotenv() -> None:
    env_file = Path(__file__).parent / ".env"
    if not env_file.exists():
        return
    for line in env_file.read_text(encoding="utf-8").splitlines():
        line = line.strip()
        if not line or line.startswith("#") or "=" not in line:
            continue
        key, _, val = line.partition("=")
        key, val = key.strip(), val.strip().strip('"').strip("'")
        if key and key not in os.environ:
            os.environ[key] = val


_load_dotenv()

import click
from rich.console import Console

from osint_brief.agent import MAX_CALLS, run_agent
from osint_brief.brief import render
from osint_brief.demo import get_demo_brief

console = Console(legacy_windows=False)


@click.group()
def cli() -> None:
    """OSINT Brief Generator — autonomous open-source intelligence collection.

    Searches news (GDELT), arXiv, USPTO patents, SEC EDGAR, and GitHub,
    then synthesizes a SITREP-style brief with per-finding confidence ratings
    (HIGH / MEDIUM / LOW) mirroring real intelligence community tradecraft.
    """


@cli.command()
@click.argument("target")
@click.option(
    "--max-calls",
    default=MAX_CALLS,
    show_default=True,
    help="Maximum tool calls in the collection loop.",
)
def brief(target: str, max_calls: int) -> None:
    """Collect intelligence on TARGET and produce a structured OSINT brief.

    \b
    TARGET can be a company, technology, or geopolitical topic.

    \b
    Examples:
      python main.py brief "Anduril Industries"
      python main.py brief "hypersonic glide vehicle"
      python main.py brief "SMIC semiconductor supply chain" --max-calls 10
    """
    api_key = os.environ.get("ANTHROPIC_API_KEY", "")
    if not api_key:
        console.print(
            "[red]Error:[/red] ANTHROPIC_API_KEY not set.\n"
            "Copy [bold].env.example[/bold] → [bold].env[/bold] and add your key.\n"
            "[dim]To see a demo without a key: python main.py demo[/dim]"
        )
        sys.exit(1)

    console.print(f"\n[bold cyan]Target:[/bold cyan] {target}")
    console.print(f"[dim]Starting autonomous collection loop (max {max_calls} tool calls)...[/dim]\n")

    def _on_step(tool: str, query: str, count: int) -> None:
        console.print(f"  [dim]→[/dim] [cyan]{tool}[/cyan]  {query[:55]}  [green]{count} results[/green]")

    result = run_agent(target, max_calls=max_calls, api_key=api_key, on_tool_call=_on_step)

    console.print("\n[dim]Synthesizing brief...[/dim]\n")
    render(result, console, demo=False)


@cli.command()
def demo() -> None:
    """Show a pre-built OSINT brief for Palantir Technologies (no API key required).

    \b
    Demonstrates the full SITREP output: executive summary, HIGH/MEDIUM/LOW
    confidence findings, intelligence gaps, and a multi-paragraph assessment.
    All data is SYNTHETIC for illustration purposes.
    """
    console.print("\n[dim]Loading pre-built demo brief — no API calls made...[/dim]")
    render(get_demo_brief(), console, demo=True)


if __name__ == "__main__":
    cli()
