from fastapi import APIRouter, Depends, HTTPException
from fastapi.responses import Response
from sqlalchemy.orm import Session
from app.database.db import get_db
from app.database.repository import list_runs, get_run
from app.schemas import ResearchRequest
from app.services.research_service import conduct_research
from app.services.pdf_service import markdown_to_pdf_bytes

router = APIRouter(prefix="/api", tags=["research"])


@router.post("/research")
def create_research(request: ResearchRequest, db: Session = Depends(get_db)):
    try:
        record = conduct_research(db, request)
    except Exception as exc:
        raise HTTPException(status_code=502, detail=str(exc)) from exc
    return serialize(record)


@router.get("/research")
def research_history(db: Session = Depends(get_db)):
    return [serialize(item) for item in list_runs(db)]


@router.get("/research/{run_id}")
def research_detail(run_id: int, db: Session = Depends(get_db)):
    record = get_run(db, run_id)
    if not record:
        raise HTTPException(status_code=404, detail="Research run not found")
    return serialize(record)


def serialize(record):
    return {
        "run_id": record.id,
        "query": record.query,
        "status": record.status,
        "report": record.report,
        "sources": record.sources or [],
        "findings": record.findings or [],
        "verification": record.verification or [],
        "analysis": record.analysis or {},
        "created_at": record.created_at.isoformat() if record.created_at else None,
    }


@router.get("/research/{run_id}/pdf")
def download_report_pdf(run_id: int, db: Session = Depends(get_db)):
    record = get_run(db, run_id)
    if not record:
        raise HTTPException(status_code=404, detail="Research run not found")
    pdf_bytes = markdown_to_pdf_bytes(record.report or "No report content.")
    return Response(
        content=pdf_bytes,
        media_type="application/pdf",
        headers={
            "Content-Disposition": f'attachment; filename="smart_n_ai_report_{run_id}.pdf"'
        },
    )
