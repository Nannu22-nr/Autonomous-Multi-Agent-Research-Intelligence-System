from sqlalchemy.orm import Session
from app.database.models import ResearchRun


def save_run(db: Session, payload: dict) -> ResearchRun:
    record = ResearchRun(**payload)
    db.add(record)
    db.commit()
    db.refresh(record)
    return record


def list_runs(db: Session, limit: int = 30):
    return db.query(ResearchRun).order_by(ResearchRun.id.desc()).limit(limit).all()


def get_run(db: Session, run_id: int):
    return db.query(ResearchRun).filter(ResearchRun.id == run_id).first()
