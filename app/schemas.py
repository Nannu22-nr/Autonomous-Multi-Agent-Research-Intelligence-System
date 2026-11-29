from pydantic import BaseModel, Field
from typing import Optional


class ResearchRequest(BaseModel):
    query: str = Field(min_length=8, max_length=2000)
    max_sources: int = Field(default=12, ge=3, le=30)
    include_web: bool = True
    include_academic: bool = True


class Source(BaseModel):
    title: str
    url: str
    source_type: str = "web"
    published_date: Optional[str] = None
    snippet: str = ""


class ResearchResponse(BaseModel):
    run_id: int
    query: str
    status: str
    report: str
    sources: list[dict]
    findings: list[dict]
    verification: list[dict]
    analysis: dict
