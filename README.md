# OSINT Brief Generator

Autonomous open-source intelligence collection CLI. Give it a company, technology, or geopolitical topic — it runs a bounded agentic loop across five public sources, then synthesizes a SITREP-style intelligence brief with per-finding confidence ratings (HIGH / MEDIUM / LOW) mirroring real IC tradecraft.

**62 tests passing. CLI only. No web deployment needed.**

## What It Does

```
python main.py brief "Anduril Industries"
python main.py brief "hypersonic glide vehicle" --max-calls 10
python main.py demo   # pre-built brief, no API key needed
```

The agent loop (max 8 calls, following GhostTrace's Deep Trace pattern):

1. Claude Haiku decides which source to query next and with what search string
2. That source is queried and results are returned
3. Results are fed back to Claude, which decides the next action
4. Repeat until Claude declares "synthesize" or the call cap is reached
5. Final synthesis call produces the structured SITREP brief

Claude never repeats the same query and skips unknown tool names — the loop is bounded and inspectable.

## Sources Queried

| Source | What It Finds | API Key? |
|--------|---------------|----------|
| GDELT | Recent news articles (global coverage) | None |
| arXiv | Academic preprints and research papers | None |
| USPTO PatentsView | Patent filings by title and abstract | None |
| SEC EDGAR | 10-K, 8-K, DEF 14A filings (full-text search) | None |
| GitHub | Public repositories by stars and relevance | None |

No source API keys required. Only `ANTHROPIC_API_KEY` is needed to run live collection.

## SITREP Output Format

```
OSINT BRIEF — ANDURIL INDUSTRIES
Classification: UNCLASSIFIED // OPEN SOURCES ONLY
Prepared: 2026-06-21 14:32 UTC | Tool calls: 6/8 | Raw results: 31

EXECUTIVE SUMMARY
...

KEY FINDINGS
[1] Finding text — Confidence: HIGH
    Basis: Two independent sources corroborate...
    ↳ https://source-url.com

GAPS IN KNOWLEDGE
◆ No SEC filings found — private company

INTELLIGENCE ASSESSMENT
...three-paragraph analytical synthesis...

SOURCE LOG
Tool          Query                    N   Rationale
search_news   Anduril defense 2026     8   Start with current events...
search_sec    Anduril Industries 10-K  0   Check for public disclosures...
```

## Confidence Levels (IC Tradecraft)

| Level | Criteria |
|-------|----------|
| **HIGH** | Two or more independent sources corroborate; OR primary document (SEC filing, patent grant) confirms; AND content is recent (<6 months) |
| **MEDIUM** | Single credible source; OR indirect evidence; OR partially corroborated; OR data is 6–18 months old |
| **LOW** | Single secondary source only; OR based on inference; OR not independently verifiable |

## Setup

```bash
pip install -r requirements.txt
copy .env.example .env   # then add ANTHROPIC_API_KEY
python main.py demo      # verify it works (no API key needed)
python main.py brief "Palantir Technologies"
```

## Architecture

```
osint_brief/
├── agent.py      # bounded agentic loop — JSON-proposal pattern (GhostTrace Deep Trace)
├── brief.py      # Rich SITREP renderer with confidence color-coding
├── demo.py       # pre-built Palantir brief — no API key needed
├── models.py     # RawResult, ToolCall, Finding, OsintBrief dataclasses
└── sources/
    ├── news.py   # GDELT v2 artlist API
    ├── arxiv.py  # arXiv Atom feed (xml.etree.ElementTree)
    ├── patents.py # PatentsView API v1
    ├── sec.py    # EDGAR full-text search (EFTS)
    └── github.py # GitHub Search API
```

The agent uses Claude's JSON-proposal pattern (same as the Fault Injector agentic loop and GhostTrace Deep Trace): Claude proposes `{"action": "search", "tool": "...", "query": "..."}` or `{"action": "synthesize"}`, the code executes it, results are fed back, repeat. No Anthropic tool-use API needed — pure JSON round-trips, fully inspectable, easy to test with mocks.

## Portfolio Context

P34 in the JakPot42 defense analytics portfolio. Designed as the prose-output layer for an OSINT toolchain that also includes:
- **P5 SENTINEL** — adversary narrative clustering and DISARM TTP detection
- **P50 FL OSINT Triage** — foreign-language RSS scoring (TASS, RT, Global Times, IRNA)
- **P34 OSINT Brief** — structured SITREP synthesis from public sources (this tool)

All three feed into the **Analyst's Desk** product concept (Phase 6).

All sources are publicly available open-source information. Verify all findings independently before acting on them.
