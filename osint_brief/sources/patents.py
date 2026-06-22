import json

import requests

from osint_brief.models import RawResult

_BASE = "https://search.patentsview.org/api/v1/patent/"
_TIMEOUT = 15


def search(query: str, max_results: int = 5) -> list[RawResult]:
    """Search USPTO patent filings via PatentsView API v1."""
    try:
        params = {
            "q": json.dumps({"_text_any": {"patent_abstract": query}}),
            "f": json.dumps(["patent_id", "patent_title", "patent_abstract", "patent_date", "assignees"]),
            "o": json.dumps({"per_page": max_results, "sort_by": "patent_date", "sort_order": "desc"}),
        }
        resp = requests.get(_BASE, params=params, timeout=_TIMEOUT)
        resp.raise_for_status()
        data = resp.json()
    except Exception:
        return []

    results = []
    for p in data.get("patents", []):
        title = (p.get("patent_title") or "").strip()
        if not title:
            continue

        assignees = p.get("assignees") or []
        assignee_org = assignees[0].get("assignee_organization", "") if assignees else ""
        snippet = f"Assignee: {assignee_org}" if assignee_org else ""
        patent_id = p.get("patent_id") or ""

        results.append(RawResult(
            source_type="patents",
            title=title,
            snippet=snippet,
            url=f"https://patents.google.com/patent/US{patent_id}" if patent_id else "",
            date=p.get("patent_date") or "",
        ))
    return results
