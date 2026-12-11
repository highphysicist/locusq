from locusq.kernels.quantum import (
    analyze_grover,
    enumeration_query_bound,
    grover_success_probability,
)
from locusq.kernels.surrogate import evaluate_surrogate, hybrid_surrogate_search


def test_grover_small_known_case() -> None:
    estimate = analyze_grover(4, 1)
    assert estimate.iterations == 1
    assert estimate.success_probability > 0.99


def test_zero_matches_are_explicit() -> None:
    assert analyze_grover(100, 0).success_probability == 0
    assert enumeration_query_bound(100, 0) == 10


def test_surrogate_metrics_and_verification() -> None:
    values = list(range(10))
    surrogate = lambda value: value >= 4
    verifier = lambda value: value >= 8
    metrics = evaluate_surrogate(values, surrogate, verifier)
    result = hybrid_surrogate_search(values, surrogate, verifier, limit=2)
    assert metrics.recall == 1
    assert metrics.false_positives == 4
    assert result.indices == [8, 9]

