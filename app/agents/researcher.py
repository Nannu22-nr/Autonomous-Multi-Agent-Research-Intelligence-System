from app.llm import invoke_text, extract_json


def research_agent(state: dict) -> dict:
    sources = state.get("sources", [])
    if not sources:
        return {"findings": [], "research_notes": "No sources were returned by the search providers."}

    evidence = []
    for index, source in enumerate(sources, 1):
        evidence.append({
            "source_id": index,
            "title": source.get("title", ""),
            "url": source.get("url", ""),
            "type": source.get("source_type", ""),
            "date": source.get("published_date", ""),
            "snippet": source.get("snippet", "")[:1800],
        })

    prompt = f'''You are the research analyst for Smart N AI.
Use ONLY the supplied source records. Do not add facts from memory.
Extract useful findings. Return valid JSON only: an array of objects with keys:
source_id, title, summary, methodology, dataset, metrics (object),
limitations (array), evidence (array of short exact phrases or close evidence excerpts).
If a field is not stated, use null or an empty array. Do not infer numeric results.

Research question: {state["query"]}
Source records:
{evidence}
'''
    result = extract_json(invoke_text(prompt), [])
    if isinstance(result, dict):
        result = result.get("findings", [])
    if not isinstance(result, list):
        result = []
    valid = []
    for item in result:
        if isinstance(item, dict):
            valid.append(item)
    return {"findings": valid}
