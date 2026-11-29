from app.tools.academic_search import search_academic
from app.tools.web_search import search_web


def search_agent(state: dict) -> dict:
    plan = state.get("plan", {})
    queries = plan.get("search_queries") or [state["query"]]
    max_sources = state.get("max_sources", 12)
    sources = []
    per_query = max(2, max_sources // max(1, len(queries)))
    for query in queries[:5]:
        if state.get("include_academic", True):
            sources.extend(search_academic(query, per_query))
        if state.get("include_web", True):
            sources.extend(search_web(query, per_query))
    unique = {}
    for source in sources:
        url = source.get("url")
        if url and url not in unique:
            unique[url] = source
    return {"sources": list(unique.values())[:max_sources]}
