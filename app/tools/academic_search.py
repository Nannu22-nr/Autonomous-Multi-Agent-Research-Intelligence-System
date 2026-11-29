import requests
import arxiv
from app.config import settings


def search_openalex(query: str, limit: int = 6) -> list[dict]:
    url = "https://api.openalex.org/works"
    params = {"search": query, "per-page": min(limit, 10), "select": "id,doi,title,publication_year,authorships,primary_location,abstract_inverted_index"}
    try:
        response = requests.get(url, params=params, timeout=settings.request_timeout)
        response.raise_for_status()
        works = response.json().get("results", [])
    except requests.RequestException:
        works = []

    results = []
    for work in works:
        title = work.get("title") or "Untitled work"
        location = work.get("primary_location") or {}
        source = location.get("landing_page_url") or work.get("doi") or work.get("id") or ""
        abstract = reconstruct_abstract(work.get("abstract_inverted_index"))
        authors = work.get("authorships") or []
        author_names = [a.get("author", {}).get("display_name", "") for a in authors[:5]]
        results.append({
            "title": title,
            "url": source if source.startswith("http") else f"https://doi.org/{source}",
            "source_type": "academic",
            "published_date": str(work.get("publication_year") or ""),
            "snippet": abstract[:1200] if abstract else "Abstract not available from OpenAlex.",
            "authors": author_names,
        })
    return results


def reconstruct_abstract(index):
    if not index:
        return ""
    words = [""] * (max(max(pos) for pos in index.values()) + 1)
    for word, positions in index.items():
        for pos in positions:
            words[pos] = word
    return " ".join(words)


def search_arxiv(query: str, limit: int = 4) -> list[dict]:
    try:
        search = arxiv.Search(query=query, max_results=min(limit, 8), sort_by=arxiv.SortCriterion.Relevance)
        client = arxiv.Client()
        return [{
            "title": result.title,
            "url": result.entry_id,
            "source_type": "academic",
            "published_date": result.published.strftime("%Y-%m-%d"),
            "snippet": (result.summary or "")[:1200],
            "authors": [a.name for a in result.authors[:5]],
        } for result in client.results(search)]
    except Exception:
        return []


def search_academic(query: str, limit: int = 8) -> list[dict]:
    openalex = search_openalex(query, max(1, limit - 3))
    arxiv_results = search_arxiv(query, min(3, limit))
    seen, output = set(), []
    for item in openalex + arxiv_results:
        key = item.get("url") or item.get("title")
        if key and key not in seen:
            seen.add(key)
            output.append(item)
    return output[:limit]
