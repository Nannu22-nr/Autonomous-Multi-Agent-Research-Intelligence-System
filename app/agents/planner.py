from app.llm import invoke_text, extract_json


def planner_agent(state: dict) -> dict:
    prompt = f'''You are the research planning component of Smart N AI.
Create a focused research plan for the user question below.
Return valid JSON only with keys: topic, objectives (array), subtasks (array),
search_queries (array), inclusion_criteria (array), limitations_to_check (array).
Keep queries specific and useful. Do not invent sources.

Question:
{state["query"]}
'''
    fallback = {
        "topic": state["query"],
        "objectives": ["Find relevant evidence", "Compare findings", "Identify limitations"],
        "subtasks": [state["query"]],
        "search_queries": [state["query"]],
        "inclusion_criteria": ["Relevant to the research question", "Source URL available"],
        "limitations_to_check": ["Differences in data and evaluation setup"],
    }
    plan = extract_json(invoke_text(prompt), fallback)
    if not isinstance(plan, dict):
        plan = fallback
    return {"plan": plan}
