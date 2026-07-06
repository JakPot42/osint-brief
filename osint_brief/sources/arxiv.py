"""
arXiv search tool, adapted onto the shared arxiv_client.py (reconciled with
tech_scanner's client, which additionally needs author affiliations that
this project doesn't use).

Delegates to osint_brief.arxiv_client.search() and adapts its ArxivPaper
records into this project's own RawResult shape -- same "reconciled client,
thin per-consumer adapter" pattern used for the SAM.gov client in the
Analyst's Desk shared core.
"""
from osint_brief.arxiv_client import search as _search_papers
from osint_brief.models import RawResult


def search(query: str, max_results: int = 5) -> list[RawResult]:
    """Search academic preprints via arXiv Atom feed."""
    papers = _search_papers(query, max_results=max_results, prefix_all=True)
    return [
        RawResult(
            source_type="arxiv",
            title=paper.title,
            snippet=paper.abstract[:250],
            url=paper.url,
            date=paper.published_date,
        )
        for paper in papers
    ]
