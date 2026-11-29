from app.llm import invoke_text, extract_json


def verification_agent(state: dict) -> dict:
    findings = state.get("findings", [])
    source_map = {str(i + 1): s for i, s in enumerate(state.get("sources", []))}
    prompt = f'''You are an evidence auditor. Evaluate each finding against its cited source record.
Do not decide that a claim is true merely because it sounds plausible.
Return valid JSON only as an array of objects with keys:
source_id, status (supported/partially_supported/unsupported),
reason, evidence_found (array), claims_requiring_review (array).
A source snippet may be incomplete; in that case use partially_supported or unsupported.
Findings: {findings}
Source records: {source_map}
'''
    result = extract_json(invoke_text(prompt), [])
    if isinstance(result, dict):
        result = result.get("verification", [])
    if not isinstance(result, list):
        result = []
    normalized = []
    for item in result:
        if isinstance(item, dict):
            normalized.append(item)
    return {"verification": normalized}
