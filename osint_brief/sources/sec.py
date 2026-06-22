from datetime import date
from urllib.parse import quote

import requests

from osint_brief.models import RawResult

_BASE = "https://efts.sec.gov/LATEST/search-index"
_TIMEOUT = 10
_HEADERS = {"User-Agent": "osint-brief/1.0 research@example.com"}


def search(query: str, max_results: int = 5) -> list[RawResult]:
    """Search SEC EDGAR full-text filings index."""
    try:
        resp = requests.get(
            _BASE,
            params={
                "q": f'"{query}"',
                "dateRange": "custom",
                "startdt": "2023-01-01",
                "enddt": str(date.today()),
            },
            headers=_HEADERS,
            timeout=_TIMEOUT,
        )
        resp.raise_for_status()
        data = resp.json()
    except Exception:
        return []

    hits = (data.get("hits") or {}).get("hits") or []
    results = []
    for h in hits[:max_results]:
        src = h.get("_source") or {}
        entity = (src.get("entity_name") or "").strip()
        form_type = src.get("form_type") or ""
        file_date = src.get("file_date") or ""
        description = (src.get("description") or "")[:200]

        title = f"{entity} — {form_type} ({file_date})" if entity else form_type
        if not title.strip():
            continue

        browse_url = (
            f"https://www.sec.gov/cgi-bin/browse-edgar?company={quote(entity)}"
            f"&CIK=&type={quote(form_type)}&action=getcompany"
        )
        results.append(RawResult(
            source_type="sec",
            title=title,
            snippet=description,
            url=browse_url,
            date=file_date,
        ))
    return results
