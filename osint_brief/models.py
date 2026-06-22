from __future__ import annotations

from dataclasses import dataclass, field
from typing import Literal

Confidence = Literal["HIGH", "MEDIUM", "LOW"]


@dataclass
class RawResult:
    source_type: str  # "news" | "arxiv" | "patents" | "sec" | "github"
    title: str
    snippet: str
    url: str
    date: str = ""


@dataclass
class ToolCall:
    iteration: int
    tool: str
    query: str
    rationale: str
    results: list[RawResult]


@dataclass
class Finding:
    text: str
    confidence: Confidence
    basis: str
    sources: list[str] = field(default_factory=list)


@dataclass
class OsintBrief:
    target: str
    prepared_at: str
    tool_calls_used: int
    tool_calls_max: int
    total_raw_results: int
    executive_summary: str
    key_findings: list[Finding]
    gaps: list[str]
    assessment: str
    source_log: list[ToolCall]
