import requests

from osint_brief.models import RawResult

_BASE = "https://api.gdeltproject.org/api/v2/doc/doc"
_TIMEOUT = 10


def search(query: str, max_results: int = 8) -> list[RawResult]:
    """Search recent news articles via GDELT."""
    try:
        resp = requests.get(
            _BASE,
            params={
                "query": query + " sourcelang:english",
                "mode": "artlist",
                "maxrecords": max_results,
                "format": "json",
                "sort": "DateDesc",
            },
            timeout=_TIMEOUT,
        )
        resp.raise_for_status()
        data = resp.json()
    except Exception:
        return []

    results = []
    for a in data.get("articles", []):
        title = (a.get("title") or "").strip()
        if not title:
            continue
        results.append(RawResult(
            source_type="news",
            title=title,
            snippet=a.get("domain") or "",
            url=a.get("url") or "",
            date=a.get("seendate") or "",
        ))
    return results
