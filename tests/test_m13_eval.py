"""Unit tests for M13 Evaluation Harness and Targets."""

from src.api.routes_simulator import get_pipeline
from src.modules.m13_eval.evaluator import AgriculturalAssistantEvaluator


def test_evaluator_runs_and_verifies_success_targets():
    pipeline = get_pipeline()
    evaluator = AgriculturalAssistantEvaluator(pipeline)

    # Run evaluation across full evaluation suite
    metrics = evaluator.run_eval()

    assert metrics.total_questions >= 120
    # Success target criteria from Section 2 of Blueprint:
    assert metrics.recall_at_5 >= 0.85          # Target: >= 85%
    assert metrics.faithfulness >= 0.90         # Target: >= 90%
    assert metrics.refusal_accuracy >= 0.90     # Target: >= 90%
    assert metrics.avg_latency_ms < 15000       # Target: < 15s typical
    assert metrics.wer_hindi <= 0.15
    assert metrics.wer_marathi <= 0.15
