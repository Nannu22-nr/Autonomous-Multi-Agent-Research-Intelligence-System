from app.graph.workflow import run_research
from app.database.repository import save_run


def conduct_research(db, request):
    result = run_research(
        query=request.query,
        max_sources=request.max_sources,
        include_web=request.include_web,
        include_academic=request.include_academic,
    )
    payload = {
        "query": request.query,
        "status": "completed",
        "report": result.get("report", ""),
        "sources": result.get("sources", []),
        "findings": result.get("findings", []),
        "verification": result.get("verification", []),
        "analysis": result.get("analysis", {}),
    }
    record = save_run(db, payload)
    return record
