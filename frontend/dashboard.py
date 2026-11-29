import os
from pathlib import Path

import pandas as pd
import requests
import streamlit as st

API_URL = os.getenv("API_BASE_URL", "http://localhost:8000")

STATUS_BADGES = {
    "supported": ("Supported", "green"),
    "partially_supported": ("Partly supported", "orange"),
    "unsupported": ("Not supported", "red"),
}

EXAMPLES = [
    "How effective is intermittent fasting for weight loss compared with calorie restriction?",
    "What are the main approaches to reducing hallucinations in large language models?",
    "What does the evidence say about remote work and productivity?",
]

st.set_page_config(page_title="Smart N AI", layout="wide")

style = Path(__file__).with_name("style.css").read_text(encoding="utf-8")
st.markdown(f"<style>{style}</style>", unsafe_allow_html=True)


def api_error(exc):
    response = getattr(exc, "response", None)
    if response is not None:
        try:
            return str(response.json().get("detail", response.text))
        except ValueError:
            return response.text
    return str(exc)


def load_history():
    try:
        response = requests.get(f"{API_URL}/api/research", timeout=5)
        response.raise_for_status()
        return response.json()
    except requests.RequestException:
        return None


def start_run(query, max_sources, include_web, include_academic):
    response = requests.post(
        f"{API_URL}/api/research",
        json={
            "query": query,
            "max_sources": max_sources,
            "include_web": include_web,
            "include_academic": include_academic,
        },
        timeout=600,
    )
    response.raise_for_status()
    return response.json()


def fetch_pdf(run_id):
    cache = st.session_state.setdefault("pdf_cache", {})
    if run_id not in cache:
        try:
            response = requests.get(f"{API_URL}/api/research/{run_id}/pdf", timeout=30)
            cache[run_id] = response.content if response.ok else None
        except requests.RequestException:
            return None
    return cache[run_id]


def use_example(text):
    st.session_state["query"] = text


def select_run(run):
    st.session_state["active_run"] = run


def as_list(value):
    if isinstance(value, list):
        return [str(item) for item in value if item]
    return []


def short(text, limit):
    text = " ".join(str(text).split())
    return text if len(text) <= limit else text[: limit - 1].rstrip() + "..."


def render_report(run):
    markdown_col, pdf_col, spacer = st.columns([1.2, 1, 5])
    run_id = run.get("run_id", "latest")
    markdown_col.download_button(
        "Download Markdown",
        data=run.get("report", ""),
        file_name=f"smart_n_ai_report_{run_id}.md",
        mime="text/markdown",
    )
    pdf_bytes = fetch_pdf(run.get("run_id"))
    if pdf_bytes:
        pdf_col.download_button(
            "Download PDF",
            data=pdf_bytes,
            file_name=f"smart_n_ai_report_{run_id}.pdf",
            mime="application/pdf",
        )
    with st.container(key="report"):
        st.markdown(run.get("report") or "No report was generated.")


def render_sources(run):
    sources = run.get("sources", [])
    if not sources:
        st.info("The search providers returned no sources for this question.")
        return
    table = pd.DataFrame(
        [
            {
                "Title": source.get("title", "Untitled"),
                "Type": str(source.get("source_type", "")).title(),
                "Year": str(source.get("published_date") or "")[:4],
                "Link": source.get("url", ""),
            }
            for source in sources
        ]
    )
    st.dataframe(
        table,
        hide_index=True,
        width="stretch",
        column_config={
            "Title": st.column_config.TextColumn(width="large"),
            "Link": st.column_config.LinkColumn("Link", display_text="Open"),
        },
    )
    with st.expander("Source snippets"):
        for index, source in enumerate(sources, 1):
            st.markdown(f"**[{index}] {source.get('title', 'Untitled')}**")
            st.caption(short(source.get("snippet") or "No snippet available.", 600))


def render_findings(run):
    findings = run.get("findings", [])
    if not findings:
        st.info("No findings could be extracted from the collected sources.")
        return
    verdicts = {str(v.get("source_id")): v for v in run.get("verification", [])}
    for finding in findings:
        verdict = verdicts.get(str(finding.get("source_id")), {})
        label, color = STATUS_BADGES.get(verdict.get("status"), ("Not checked", "gray"))
        st.markdown(f"**{finding.get('title') or 'Untitled source'}**")
        st.badge(label, color=color)
        if finding.get("summary"):
            st.write(finding["summary"])
        details = []
        if finding.get("methodology"):
            details.append(f"Method: {finding['methodology']}")
        if finding.get("dataset"):
            details.append(f"Data: {finding['dataset']}")
        metrics = finding.get("metrics")
        if isinstance(metrics, dict) and metrics:
            details.append("Metrics: " + ", ".join(f"{k} {v}" for k, v in metrics.items()))
        for line in details:
            st.caption(line)
        evidence = as_list(finding.get("evidence"))
        limitations = as_list(finding.get("limitations"))
        note = verdict.get("reason")
        if evidence or limitations or note:
            with st.expander("Evidence and limitations"):
                if note:
                    st.markdown(f"**Verification note:** {note}")
                if evidence:
                    st.markdown("**Evidence from the source**")
                    st.markdown("\n".join(f"- {item}" for item in evidence))
                if limitations:
                    st.markdown("**Limitations**")
                    st.markdown("\n".join(f"- {item}" for item in limitations))
        st.divider()


def render_analysis(run):
    analysis = run.get("analysis") or {}
    summaries = analysis.get("metric_summaries")
    if not summaries:
        st.info(analysis.get("summary", "No numeric metrics were extracted from these sources."))
        return
    table = pd.DataFrame(summaries).T.rename_axis("Metric").reset_index()
    table.columns = ["Metric", "Count", "Mean", "Median", "Std. deviation"]
    st.dataframe(table, hide_index=True, width="stretch")
    st.caption(
        "These figures come from different studies with different setups, "
        "so treat the averages as a rough guide."
    )
    observations = analysis.get("numeric_observations", [])
    if observations:
        with st.expander("Individual values"):
            st.dataframe(
                pd.DataFrame(observations).rename(
                    columns={"metric": "Metric", "value": "Value", "source": "Source"}
                ),
                hide_index=True,
                width="stretch",
            )


def render_run(run):
    findings = run.get("findings", [])
    verdicts = run.get("verification", [])
    supported = sum(1 for v in verdicts if v.get("status") == "supported")
    st.subheader(short(run.get("query", ""), 220))
    sources_col, findings_col, supported_col = st.columns(3)
    sources_col.metric("Sources", len(run.get("sources", [])))
    findings_col.metric("Findings", len(findings))
    supported_col.metric("Supported findings", f"{supported} of {len(findings)}")

    report_tab, sources_tab, findings_tab, analysis_tab = st.tabs(
        ["Report", "Sources", "Findings", "Analysis"]
    )
    with report_tab:
        render_report(run)
    with sources_tab:
        render_sources(run)
    with findings_tab:
        render_findings(run)
    with analysis_tab:
        render_analysis(run)


if st.session_state.get("history") is None:
    st.session_state["history"] = load_history()

with st.sidebar:
    st.subheader("Search settings")
    max_sources = st.slider("Maximum sources", 3, 30, 12)
    include_academic = st.toggle("Academic sources", value=True)
    include_web = st.toggle("Web sources", value=True)
    st.divider()
    st.subheader("Previous research")
    history = st.session_state.get("history")
    if history is None:
        st.caption("History is unavailable because the API is not reachable.")
    elif not history:
        st.caption("Your finished reports will appear here.")
    else:
        for item in history[:15]:
            st.button(
                short(item["query"], 70),
                key=f"history_{item['run_id']}",
                on_click=select_run,
                args=(item,),
                type="tertiary",
                width="stretch",
            )

st.title("Smart N AI")
st.write("Ask a research question and get a cited report built from academic and web sources.")

query = st.text_area(
    "Research question",
    key="query",
    height=110,
    placeholder="Describe what you want to find out, in a sentence or two.",
)
run_clicked = st.button(
    "Run research",
    type="primary",
    disabled=len(query.strip()) < 8 or not (include_academic or include_web),
)
if not (include_academic or include_web):
    st.caption("Turn on at least one source type in the sidebar.")

if run_clicked:
    result, failure = None, None
    with st.status("Researching. This can take a few minutes.", expanded=True) as status:
        st.write("Planning, searching sources, extracting findings and checking them against the sources.")
        try:
            result = start_run(query.strip(), max_sources, include_web, include_academic)
            status.update(label="Research complete", state="complete", expanded=False)
        except requests.RequestException as exc:
            failure = api_error(exc)
            status.update(label="Research failed", state="error")
    if failure:
        st.error(f"The research run failed: {failure}")
    else:
        st.session_state["active_run"] = result
        st.session_state["history"] = load_history()
        st.rerun()

active_run = st.session_state.get("active_run")
if active_run:
    st.divider()
    render_run(active_run)
elif not query.strip():
    st.write("")
    st.markdown("**Not sure where to start? Try one of these.**")
    for example in EXAMPLES:
        st.button(example, on_click=use_example, args=(example,), width="stretch")
