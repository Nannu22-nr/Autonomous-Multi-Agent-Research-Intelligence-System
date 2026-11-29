from ddgs import DDGS


def search_web(query: str, limit: int = 6) -> list[dict]:
    try:
        results = DDGS().text(query, max_results=limit)
    except Exception:
        return []
    output = []
    for item in results or []:
        output.append({
            "title": item.get("title") or "Untitled page",
            "url": item.get("href") or item.get("url") or "",
            "source_type": "web",
            "published_date": item.get("date") or "",
            "snippet": item.get("body") or "",
        })
    return [item for item in output if item["url"]]
