from app.llm import invoke_text


def report_agent(state: dict) -> dict:
    sources = state.get("sources", [])
    findings = state.get("findings", [])
    verification = state.get("verification", [])
    analysis = state.get("analysis", {})
    source_lines = []
    for i, source in enumerate(sources, 1):
        source_lines.append(
            f"[{i}] {source.get('title','Untitled')} ({source.get('published_date','')}) - {source.get('url','')}"
        )
    prompt = f'''Write a clear, professional research report in Markdown for Smart N AI.
Use only supplied findings and analysis. Do not invent facts, results, authors, or citations.
Cite sources using [1], [2] matching the source list. Distinguish evidence-backed statements
from uncertain or missing information. Include sections: Executive Summary, Scope and Method,
Key Findings, Comparative Analysis, Research Gaps, Limitations, Conclusion, References.
If evidence is insufficient, say so plainly.

Question: {state["query"]}
Plan: {state.get("plan", {})}
Findings: {findings}
Verification results: {verification}
Computed analysis: {analysis}
Source list:
{chr(10).join(source_lines)}
'''
    report = invoke_text(prompt)
    return {"report": report}
