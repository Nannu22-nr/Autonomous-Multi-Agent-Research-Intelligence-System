from langgraph.graph import StateGraph, START, END
from app.graph.state import ResearchState
from app.agents.planner import planner_agent
from app.agents.searcher import search_agent
from app.agents.researcher import research_agent
from app.agents.verifier import verification_agent
from app.agents.analyst import analysis_agent
from app.agents.reporter import report_agent


def build_graph():
    graph = StateGraph(ResearchState)
    graph.add_node("planner", planner_agent)
    graph.add_node("search", search_agent)
    graph.add_node("research", research_agent)
    graph.add_node("verify", verification_agent)
    graph.add_node("analysis", analysis_agent)
    graph.add_node("report", report_agent)

    graph.add_edge(START, "planner")
    graph.add_edge("planner", "search")
    graph.add_edge("search", "research")
    graph.add_edge("research", "verify")
    graph.add_edge("verify", "analysis")
    graph.add_edge("analysis", "report")
    graph.add_edge("report", END)
    return graph.compile()


research_graph = build_graph()


def run_research(query: str, max_sources: int = 12, include_web: bool = True, include_academic: bool = True):
    initial_state = {
        "query": query,
        "max_sources": max_sources,
        "include_web": include_web,
        "include_academic": include_academic,
        "errors": [],
    }
    return research_graph.invoke(initial_state)
