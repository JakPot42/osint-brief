from rich.console import Console
from rich.rule import Rule
from rich.table import Table
from rich.text import Text

from osint_brief.models import OsintBrief

_CONFIDENCE_STYLE = {
    "HIGH": ("bold green", "HIGH"),
    "MEDIUM": ("bold yellow", "MEDIUM"),
    "LOW": ("bold red", "LOW"),
}


def render(brief: OsintBrief, console: Console, demo: bool = False) -> None:
    header = Text()
    header.append("OSINT BRIEF", style="bold white")
    header.append(f" — {brief.target.upper()}", style="bold cyan")
    if demo:
        header.append("  ⚠ DEMO", style="bold yellow")

    meta_lines = [
        "[dim]Classification:[/dim] UNCLASSIFIED // OPEN SOURCES ONLY",
        f"[dim]Prepared:[/dim]      {brief.prepared_at}",
        f"[dim]Tool calls:[/dim]    {brief.tool_calls_used} / {brief.tool_calls_max}  "
        f"[dim]Raw results:[/dim] {brief.total_raw_results}",
    ]

    from rich.panel import Panel
    console.print()
    console.print(Panel("\n".join(meta_lines), title=header, border_style="cyan", padding=(1, 2)))

    # Executive Summary
    console.print(Rule("[bold]EXECUTIVE SUMMARY[/bold]", style="cyan"))
    console.print(f"  {brief.executive_summary}")
    console.print()

    # Key Findings
    console.print(Rule("[bold]KEY FINDINGS[/bold]", style="cyan"))
    if not brief.key_findings:
        console.print("  [dim]No findings extracted.[/dim]")
    for i, finding in enumerate(brief.key_findings, 1):
        style, label = _CONFIDENCE_STYLE.get(finding.confidence, ("white", finding.confidence))
        console.print(f"  [{i}] {finding.text}")
        console.print(
            f"      Confidence: [{style}]{label}[/{style}]"
            + (f"  — {finding.basis}" if finding.basis else "")
        )
        for src in finding.sources[:2]:
            console.print(f"      [dim]↳ {src}[/dim]")
        console.print()

    # Gaps
    console.print(Rule("[bold]GAPS IN KNOWLEDGE[/bold]", style="yellow"))
    if not brief.gaps:
        console.print("  [dim]No gaps identified.[/dim]")
    for gap in brief.gaps:
        console.print(f"  [yellow]◆[/yellow] {gap}")
    console.print()

    # Assessment
    console.print(Rule("[bold]INTELLIGENCE ASSESSMENT[/bold]", style="cyan"))
    for para in brief.assessment.split("\n\n"):
        if para.strip():
            console.print(f"  {para.strip()}")
            console.print()

    # Source Log
    console.print(Rule("[bold]SOURCE LOG[/bold]", style="dim"))
    table = Table(show_header=True, header_style="bold dim", show_lines=False, box=None)
    table.add_column("#", style="dim", width=3, no_wrap=True)
    table.add_column("Tool", style="cyan", width=16, no_wrap=True)
    table.add_column("Query", width=36, no_wrap=True)
    table.add_column("N", style="dim", width=4, justify="right", no_wrap=True)
    table.add_column("Rationale", style="dim", width=38, no_wrap=True)

    for tc in brief.source_log:
        table.add_row(
            str(tc.iteration),
            tc.tool,
            tc.query[:34],
            str(len(tc.results)),
            tc.rationale[:36],
        )

    console.print(table)
    console.print()

    if demo:
        console.print(
            "[yellow dim]DEMO DATA — No live queries made. "
            "Run `python main.py brief \"<target>\"` with ANTHROPIC_API_KEY set for live collection.[/yellow dim]"
        )
    else:
        console.print(
            "[dim]All sources are publicly available open-source information. "
            "Verify all findings independently before acting.[/dim]"
        )
