from osint_brief.sources import arxiv, github, news, patents, sec

TOOLS: dict = {
    "search_news": news.search,
    "search_arxiv": arxiv.search,
    "search_patents": patents.search,
    "search_sec": sec.search,
    "search_github": github.search,
}

TOOL_DESCRIPTIONS: dict[str, str] = {
    "search_news": "Search recent news via GDELT. Best for: current events, corporate announcements, geopolitical developments.",
    "search_arxiv": "Search academic preprints on arXiv. Best for: emerging technology, scientific research, capability assessments.",
    "search_patents": "Search USPTO patent filings via PatentsView. Best for: technology capabilities, R&D investments, IP strategy.",
    "search_sec": "Search SEC EDGAR filings (10-K, 8-K, etc.). Best for: public company financials, disclosures, partnerships.",
    "search_github": "Search GitHub repositories. Best for: open-source tech adoption, developer activity, software capabilities.",
}
