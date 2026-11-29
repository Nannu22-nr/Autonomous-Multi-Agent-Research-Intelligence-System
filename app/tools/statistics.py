from statistics import mean, median, pstdev


def to_number(value):
    if isinstance(value, bool):
        return None
    if isinstance(value, (int, float)):
        return float(value)
    if isinstance(value, str):
        try:
            return float(value.strip().rstrip("%"))
        except ValueError:
            return None
    return None


def summarize_numeric_findings(findings: list[dict]) -> dict:
    observations = []
    for finding in findings:
        metrics = finding.get("metrics") or {}
        if not isinstance(metrics, dict):
            continue
        for name, raw in metrics.items():
            number = to_number(raw)
            if number is None:
                continue
            observations.append({
                "metric": str(name).strip().lower(),
                "value": number,
                "source": finding.get("title", ""),
            })

    if not observations:
        return {
            "numeric_observations": [],
            "summary": "No comparable numeric metrics were extracted.",
        }

    grouped = {}
    for item in observations:
        grouped.setdefault(item["metric"], []).append(item["value"])

    summaries = {
        name: {
            "count": len(values),
            "mean": round(mean(values), 4),
            "median": round(median(values), 4),
            "population_std": round(pstdev(values), 4) if len(values) > 1 else 0.0,
        }
        for name, values in grouped.items()
    }
    return {"numeric_observations": observations, "metric_summaries": summaries}
