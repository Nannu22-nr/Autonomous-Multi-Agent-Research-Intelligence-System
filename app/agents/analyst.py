from app.tools.statistics import summarize_numeric_findings


def analysis_agent(state: dict) -> dict:
    return {"analysis": summarize_numeric_findings(state.get("findings", []))}
