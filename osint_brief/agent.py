from __future__ import annotations

import json
import os
from datetime import datetime, timezone
from typing import Callable

import anthropic

from osint_brief.models import Finding, OsintBrief, ToolCall
from osint_brief.sources import TOOL_DESCRIPTIONS, TOOLS

MODEL = "claude-haiku-4-5-20251001"
MAX_CALLS = 8

_DECISION_SYSTEM = """\
You are an OSINT collection planner executing a bounded intelligence gathering loop.

Available tools:
{tool_descriptions}

Rules:
- Vary queries across different tools to get diverse, non-overlapping intelligence
- Never repeat the exact same query string twice
- When you have gathered sufficient intelligence, or have 1 call remaining, respond with action "synthesize"
- Respond with ONLY valid JSON — no markdown fences, no explanation text

JSON format to search:
{{"action": "search", "tool": "<tool_name>", "query": "<specific search string>", "rationale": "<one sentence why>"}}

JSON format when ready to synthesize:
{{"action": "synthesize", "rationale": "<one sentence why sufficient data is collected>"}}\
"""

_SYNTHESIS_SYSTEM = """\
You are an OSINT analyst writing a structured intelligence brief in SITREP format.

Based only on the raw intelligence provided, produce a JSON object with this exact structure:
{{
  "executive_summary": "<2-3 sentence overview — what is this target and what is its current status>",
  "key_findings": [
    {{
      "text": "<specific, factual, one-sentence finding>",
      "confidence": "HIGH",
      "basis": "<why this confidence level — cite source types explicitly>",
      "sources": ["<URL or source description>"]
    }}
  ],
  "gaps": ["<what intelligence could not be found or confirmed>"],
  "assessment": "<2-3 paragraph analytical synthesis — patterns, significance, implications>"
}}

CONFIDENCE LEVELS (IC tradecraft):
- HIGH: Two or more independent sources corroborate; OR primary document (SEC filing, patent grant) confirms; AND content is recent (<6 months)
- MEDIUM: Single credible source; OR indirect evidence; OR partially corroborated; OR data is 6-18 months old
- LOW: Single secondary source only; OR based on inference; OR not independently verifiable

Include 3-7 key findings. Include 2-5 genuine intelligence gaps (things you looked for but could not confirm).
Respond with ONLY valid JSON — no markdown, no preamble. Do not hallucinate facts not present in the sources.\
"""


def _format_history(history: list[ToolCall]) -> str:
    if not history:
        return "No searches conducted yet."
    lines = []
    for tc in history:
        previews = [f'"{r.title[:70]}"' for r in tc.results[:3]]
        more = f" (+{len(tc.results) - 3} more)" if len(tc.results) > 3 else ""
        lines.append(
            f"[{tc.iteration}] {tc.tool}('{tc.query}') "
            f"→ {len(tc.results)} results: {', '.join(previews)}{more}"
        )
    return "\n".join(lines)


def _decide_next(
    client: anthropic.Anthropic,
    target: str,
    history: list[ToolCall],
    calls_remaining: int,
) -> dict:
    tool_desc_str = "\n".join(f"- {k}: {v}" for k, v in TOOL_DESCRIPTIONS.items())
    system = _DECISION_SYSTEM.format(tool_descriptions=tool_desc_str)

    user = (
        f"Target: {target}\n\n"
        f"Tool calls remaining: {calls_remaining} / {MAX_CALLS}\n\n"
        f"Collection history:\n{_format_history(history)}\n\n"
        "Decide next action:"
    )

    msg = client.messages.create(
        model=MODEL,
        max_tokens=256,
        system=system,
        messages=[{"role": "user", "content": user}],
    )

    raw = msg.content[0].text.strip()
    # Strip markdown code fences if Claude wraps the JSON
    if raw.startswith("```"):
        raw = raw.split("```")[1]
        if raw.startswith("json"):
            raw = raw[4:]
        raw = raw.strip()
    return json.loads(raw)


def _build_source_context(history: list[ToolCall]) -> str:
    lines = []
    for tc in history:
        lines.append(f"\n=== {tc.tool.upper()} | Query: '{tc.query}' | {len(tc.results)} results ===")
        for r in tc.results:
            lines.append(f"Title: {r.title}")
            if r.snippet:
                lines.append(f"Excerpt: {r.snippet[:300]}")
            if r.url:
                lines.append(f"URL: {r.url}")
            if r.date:
                lines.append(f"Date: {r.date}")
            lines.append("")
    return "\n".join(lines)


def _synthesize(client: anthropic.Anthropic, target: str, history: list[ToolCall]) -> dict:
    user = (
        f"Target: {target}\n\n"
        f"COLLECTED INTELLIGENCE:\n{_build_source_context(history)}\n\n"
        "Produce the intelligence brief JSON:"
    )

    msg = client.messages.create(
        model=MODEL,
        max_tokens=2048,
        system=_SYNTHESIS_SYSTEM,
        messages=[{"role": "user", "content": user}],
    )

    raw = msg.content[0].text.strip()
    if raw.startswith("```"):
        raw = raw.split("```")[1]
        if raw.startswith("json"):
            raw = raw[4:]
        raw = raw.strip()
    return json.loads(raw)


def run_agent(
    target: str,
    max_calls: int = MAX_CALLS,
    api_key: str | None = None,
    on_tool_call: Callable[[str, str, int], None] | None = None,
) -> OsintBrief:
    """Run the bounded OSINT collection loop, then synthesize a SITREP brief."""
    client = anthropic.Anthropic(api_key=api_key or os.environ.get("ANTHROPIC_API_KEY"))
    history: list[ToolCall] = []
    seen_queries: set[str] = set()

    for i in range(max_calls):
        try:
            decision = _decide_next(client, target, history, calls_remaining=max_calls - i)
        except Exception:
            break

        if decision.get("action") == "synthesize":
            break

        tool_name = decision.get("tool", "")
        query = decision.get("query", "")
        rationale = decision.get("rationale", "")

        if tool_name not in TOOLS or not query or query in seen_queries:
            continue

        seen_queries.add(query)
        results = TOOLS[tool_name](query)

        history.append(ToolCall(
            iteration=i + 1,
            tool=tool_name,
            query=query,
            rationale=rationale,
            results=results,
        ))

        if on_tool_call:
            on_tool_call(tool_name, query, len(results))

    prepared_at = datetime.now(timezone.utc).strftime("%Y-%m-%d %H:%M UTC")
    total_results = sum(len(tc.results) for tc in history)

    if not history:
        return OsintBrief(
            target=target,
            prepared_at=prepared_at,
            tool_calls_used=0,
            tool_calls_max=max_calls,
            total_raw_results=0,
            executive_summary="No intelligence could be collected.",
            key_findings=[],
            gaps=["No sources were successfully queried."],
            assessment="Insufficient data to produce an assessment.",
            source_log=[],
        )

    try:
        synthesis = _synthesize(client, target, history)
    except Exception as exc:
        synthesis = {
            "executive_summary": f"Synthesis failed: {exc}",
            "key_findings": [],
            "gaps": ["Claude synthesis step failed — see source log for raw results."],
            "assessment": "",
        }

    findings = [
        Finding(
            text=f.get("text", ""),
            confidence=f.get("confidence", "LOW"),
            basis=f.get("basis", ""),
            sources=f.get("sources") or [],
        )
        for f in synthesis.get("key_findings") or []
        if f.get("text")
    ]

    return OsintBrief(
        target=target,
        prepared_at=prepared_at,
        tool_calls_used=len(history),
        tool_calls_max=max_calls,
        total_raw_results=total_results,
        executive_summary=synthesis.get("executive_summary", ""),
        key_findings=findings,
        gaps=synthesis.get("gaps") or [],
        assessment=synthesis.get("assessment", ""),
        source_log=history,
    )
