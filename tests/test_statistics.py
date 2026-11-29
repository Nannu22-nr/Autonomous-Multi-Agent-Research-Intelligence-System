from app.tools.statistics import summarize_numeric_findings


def test_summarize_dice_values():
    result = summarize_numeric_findings([
        {"title": "Paper A", "metrics": {"dice": 0.8}},
        {"title": "Paper B", "metrics": {"dice": 0.9}},
    ])
    assert result["metric_summaries"]["dice"]["count"] == 2
    assert result["metric_summaries"]["dice"]["mean"] == 0.85


def test_empty_metrics():
    result = summarize_numeric_findings([])
    assert result["numeric_observations"] == []


def test_percent_strings_and_non_numeric_values():
    result = summarize_numeric_findings([
        {"title": "A", "metrics": {"Accuracy": "90%", "notes": "n/a"}},
        {"title": "B", "metrics": {"accuracy": 80, "flag": True}},
    ])
    assert result["metric_summaries"]["accuracy"]["mean"] == 85.0
    assert "notes" not in result["metric_summaries"]
    assert "flag" not in result["metric_summaries"]
