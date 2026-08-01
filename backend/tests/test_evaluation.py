from app.evaluation.runner import run_evaluation


def test_evaluation_reports_baseline_and_enhanced_metrics() -> None:
    report = run_evaluation()

    assert report.total_cases == 10
    assert report.baseline.multi_turn_completion_rate == 0.0
    assert report.enhanced.multi_turn_completion_rate == 0.75
    assert round(report.enhanced.composite_intent_coverage, 4) == 0.8333
    assert round(report.enhanced.guardrail_block_rate, 4) == 0.6667
