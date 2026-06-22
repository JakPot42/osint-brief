import requests

from osint_brief.models import RawResult

_BASE = "https://api.github.com/search/repositories"
_TIMEOUT = 10
_HEADERS = {
    "Accept": "application/vnd.github.v3+json",
    "User-Agent": "osint-brief/1.0",
}


def search(query: str, max_results: int = 5) -> list[RawResult]:
    """Search GitHub public repositories."""
    try:
        resp = requests.get(
            _BASE,
            params={"q": query, "sort": "stars", "order": "desc", "per_page": max_results},
            headers=_HEADERS,
            timeout=_TIMEOUT,
        )
        resp.raise_for_status()
        data = resp.json()
    except Exception:
        return []

    results = []
    for item in data.get("items") or []:
        full_name = item.get("full_name") or ""
        if not full_name:
            continue

        desc = (item.get("description") or "").strip()
        lang = item.get("language") or ""
        stars = item.get("stargazers_count") or 0
        parts = [p for p in [desc[:120], lang, f"★{stars:,}"] if p]
        snippet = " | ".join(parts)

        results.append(RawResult(
            source_type="github",
            title=full_name,
            snippet=snippet,
            url=item.get("html_url") or "",
            date=(item.get("pushed_at") or "")[:10],
        ))
    return results
