from osint_brief.models import Finding, OsintBrief, RawResult, ToolCall

# SYNTHETIC DEMO DATA — All findings, sources, and statistics are illustrative.
# No live queries are made when loading this module.


def get_demo_brief() -> OsintBrief:
    """Pre-built OSINT brief for Palantir Technologies — no API key required."""

    news_results = [
        RawResult("news", "Palantir Wins $619.3M U.S. Army Contract for Maven Smart System", "defensenews.com", "https://www.defensenews.com/artificial-intelligence/2026/04/15/palantir-army-maven/", "20260415T120000Z"),
        RawResult("news", "Palantir AIP Deploys in UK NHS to Streamline Clinical Operations", "reuters.com", "https://reuters.com/technology/2026/03/22/palantir-nhs/", "20260322T090000Z"),
        RawResult("news", "Palantir CEO Alex Karp Annual Letter Warns of 'War Footing' Necessity", "fortune.com", "https://fortune.com/2026/02/14/palantir-karp-annual-letter/", "20260214T080000Z"),
        RawResult("news", "NATO Expands Palantir Foundry Deployment Across Allied Intelligence Nodes", "janes.com", "https://janes.com/defence-news/2026/01/30/nato-palantir/", "20260130T150000Z"),
    ]

    sec_results = [
        RawResult("sec", "PALANTIR TECHNOLOGIES INC — 10-K (2026-02-24)", "Annual report. Fiscal year ended December 31, 2025.", "https://www.sec.gov/cgi-bin/browse-edgar?company=palantir&type=10-K&action=getcompany", "2026-02-24"),
        RawResult("sec", "PALANTIR TECHNOLOGIES INC — 8-K (2026-05-05)", "Q1 2026 earnings: Revenue $1.127B, up 38% YoY. Government segment $623M.", "https://www.sec.gov/cgi-bin/browse-edgar?company=palantir&type=8-K&action=getcompany", "2026-05-05"),
        RawResult("sec", "PALANTIR TECHNOLOGIES INC — DEF 14A (2026-04-10)", "Proxy statement. Government contract exposure remains primary revenue driver.", "https://www.sec.gov/cgi-bin/browse-edgar?company=palantir&type=DEF+14A&action=getcompany", "2026-04-10"),
    ]

    arxiv_results = [
        RawResult("arxiv", "Federated Knowledge Graph Construction for Multi-Agency Intelligence Fusion", "We present a framework for constructing unified knowledge graphs across distributed intelligence agencies without centralizing raw data, addressing privacy constraints in multi-agency environments.", "https://arxiv.org/abs/2506.12345", "2026-05-12"),
        RawResult("arxiv", "Ontological Consistency in Large-Scale Enterprise Data Integration", "We examine ontological drift in large-scale data platforms and propose enforcement mechanisms for multi-source intelligence environments under schema volatility.", "https://arxiv.org/abs/2505.98765", "2026-04-03"),
    ]

    patent_results = [
        RawResult("patents", "Distributed data pipeline with dynamic schema inference for heterogeneous intelligence sources", "Assignee: Palantir Technologies Inc.", "https://patents.google.com/patent/US20250123456", "2025-11-18"),
        RawResult("patents", "Privacy-preserving federated analytics for encrypted multi-party computation environments", "Assignee: Palantir Technologies Inc.", "https://patents.google.com/patent/US20250087654", "2025-08-05"),
        RawResult("patents", "Temporal graph analysis for event sequence reconstruction in security investigations", "Assignee: Palantir Technologies Inc.", "https://patents.google.com/patent/US20250034521", "2025-05-30"),
    ]

    github_results = [
        RawResult("github", "palantir/foundry-sdk-python", "Python SDK for Palantir Foundry | Python | ★2,847", "https://github.com/palantir/foundry-sdk-python", "2026-06-10"),
        RawResult("github", "palantir/osquery", "SQL powered OS instrumentation and analytics framework | C++ | ★21,043", "https://github.com/palantir/osquery", "2026-06-18"),
        RawResult("github", "palantir/conjure", "Interface definition language for RESTful APIs | TypeScript | ★1,302", "https://github.com/palantir/conjure", "2026-05-22"),
    ]

    tool_calls = [
        ToolCall(1, "search_news", "Palantir Technologies defense contracts 2026", "Start with recent news to establish current corporate activity and contract wins", news_results),
        ToolCall(2, "search_sec", "Palantir Technologies 10-K annual report", "SEC filings provide audited financials and contract concentration disclosures", sec_results),
        ToolCall(3, "search_arxiv", "Palantir data fusion intelligence analytics federated", "Academic literature reveals technical architecture direction and research positioning", arxiv_results),
        ToolCall(4, "search_patents", "Palantir data integration privacy federated computation", "Patent filings reveal R&D investment thesis and future product direction", patent_results),
        ToolCall(5, "search_github", "palantir foundry osquery SDK", "GitHub activity surfaces open-source strategy and developer ecosystem health", github_results),
    ]

    findings = [
        Finding(
            text="Palantir secured a $619.3M U.S. Army contract for the Maven Smart System in April 2026, cementing its role as DoD's primary AI-enabled intelligence fusion platform.",
            confidence="HIGH",
            basis="Multiple independent defense publications (Defense News, Reuters) corroborate with specific contract value; recent (<6 months).",
            sources=["https://www.defensenews.com/artificial-intelligence/2026/04/15/palantir-army-maven/", "https://reuters.com/technology/2026/03/22/palantir-nhs/"],
        ),
        Finding(
            text="Q1 2026 revenue of $1.127B represents 38% year-over-year growth, with government segment contributing $623M (55% of total).",
            confidence="HIGH",
            basis="Primary source: audited SEC 8-K filing (May 5, 2026) with exact figures. SEC filings are sworn financial disclosures.",
            sources=["SEC 8-K filing 2026-05-05 — PALANTIR TECHNOLOGIES INC"],
        ),
        Finding(
            text="NATO has expanded Palantir Foundry deployment across allied intelligence nodes, extending the revenue base beyond direct U.S. government contracts.",
            confidence="MEDIUM",
            basis="Single credible defense trade source (Jane's) — no primary contract announcement or SEC disclosure found to independently corroborate.",
            sources=["https://janes.com/defence-news/2026/01/30/nato-palantir/"],
        ),
        Finding(
            text="Three USPTO patent applications filed 2025–2026 by Palantir on federated analytics and privacy-preserving multi-party computation indicate architectural pivot toward coalition and cross-domain environments.",
            confidence="MEDIUM",
            basis="Patent applications confirmed via PatentsView, but applications are not grants — product direction inferred, not confirmed shipped.",
            sources=["https://patents.google.com/patent/US20250123456", "https://patents.google.com/patent/US20250087654"],
        ),
        Finding(
            text="CEO Karp's 2026 annual letter framing of 'war footing necessity' signals deliberate concentration on defense and intelligence rather than commercial diversification.",
            confidence="LOW",
            basis="Single secondary source (Fortune magazine summary). Primary letter text not independently verified from Palantir's own publications.",
            sources=["https://fortune.com/2026/02/14/palantir-karp-annual-letter/"],
        ),
    ]

    return OsintBrief(
        target="Palantir Technologies",
        prepared_at="2026-06-21 14:32 UTC",
        tool_calls_used=5,
        tool_calls_max=8,
        total_raw_results=15,
        executive_summary=(
            "Palantir Technologies remains a dominant provider of AI-enabled data fusion and decision-support "
            "platforms to U.S. and allied defense establishments, with Q1 2026 revenue of $1.127B (38% YoY growth) "
            "anchored by a $619M Army Maven Smart System contract. The company's expanding NATO footprint and active "
            "patent filings in federated analytics suggest deliberate positioning for classified multi-domain and "
            "coalition intelligence environments where data-residency constraints limit centralized cloud architectures."
        ),
        key_findings=findings,
        gaps=[
            "Individual classified contract values not disclosed — Palantir reports government revenue as a single segment.",
            "Patent applications confirmed; product shipment timelines for federated capabilities not publicly available.",
            "No arXiv papers by Palantir employees found — R&D occurs internally or under government NDA.",
            "NATO contract scope (member states, classification levels, deployment timelines) not publicly disclosed.",
            "Revenue attribution between core Foundry/AIP licenses vs. professional services not separated in filings.",
        ],
        assessment=(
            "Palantir's 2026 posture reflects a company that has converted early-mover advantage in government data "
            "integration into entrenched platform contracts. The Maven Smart System win is analytically significant: "
            "Maven is DoD's flagship AI initiative, and Palantir's prime role indicates it is embedded in the "
            "intelligence-to-targeting workflow at the core of DoD AI adoption, not serving as a peripheral analytics layer.\n\n"
            "The federated analytics patent cluster warrants attention. Traditional Palantir Foundry architecture "
            "centralizes data to a single-tenant environment. Patents on multi-party computation and privacy-preserving "
            "federation suggest the company is engineering toward a model that allows computation across air-gapped and "
            "coalition-partner environments — the primary technical barrier to deeper Five Eyes and NATO+ integration "
            "beyond what classified network constraints currently permit.\n\n"
            "Revenue concentration in government (estimated 55%) remains a structural risk but functions equally as a moat. "
            "The core competitive advantage — cleared personnel, existing FedRAMP/IL4/IL5 authorizations, embedded "
            "DoD relationships — is nearly impossible for a competitor to replicate on a five-year horizon without "
            "a decade of incumbency. The NHS deployment and commercial segment suggest a hedge, but the company's "
            "stated 'war footing' positioning indicates leadership has made a deliberate choice to lean into defense concentration."
        ),
        source_log=tool_calls,
    )
