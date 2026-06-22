import xml.etree.ElementTree as ET

import requests

from osint_brief.models import RawResult

_BASE = "https://export.arxiv.org/api/query"
_NS = "http://www.w3.org/2005/Atom"
_TIMEOUT = 15


def search(query: str, max_results: int = 5) -> list[RawResult]:
    """Search academic preprints via arXiv Atom feed."""
    try:
        resp = requests.get(
            _BASE,
            params={
                "search_query": f"all:{query}",
                "max_results": max_results,
                "sortBy": "submittedDate",
                "sortOrder": "descending",
            },
            timeout=_TIMEOUT,
        )
        resp.raise_for_status()
        root = ET.fromstring(resp.text)
    except Exception:
        return []

    results = []
    for entry in root.findall(f"{{{_NS}}}entry"):
        title_el = entry.find(f"{{{_NS}}}title")
        summary_el = entry.find(f"{{{_NS}}}summary")
        id_el = entry.find(f"{{{_NS}}}id")
        published_el = entry.find(f"{{{_NS}}}published")

        title = (title_el.text or "").strip().replace("\n", " ") if title_el is not None else ""
        summary = (summary_el.text or "").strip()[:250] if summary_el is not None else ""
        url = (id_el.text or "").strip() if id_el is not None else ""
        date = (published_el.text or "")[:10] if published_el is not None else ""

        if not title:
            continue
        results.append(RawResult(
            source_type="arxiv",
            title=title,
            snippet=summary,
            url=url,
            date=date,
        ))
    return results
