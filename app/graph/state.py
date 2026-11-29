from typing import TypedDict, Any


class ResearchState(TypedDict, total=False):
    query: str
    max_sources: int
    include_web: bool
    include_academic: bool
    plan: dict[str, Any]
    sources: list[dict[str, Any]]
    findings: list[dict[str, Any]]
    verification: list[dict[str, Any]]
    analysis: dict[str, Any]
    report: str
    errors: list[str]
