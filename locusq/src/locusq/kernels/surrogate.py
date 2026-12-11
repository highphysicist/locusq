from __future__ import annotations

from collections.abc import Callable, Sequence
from dataclasses import dataclass
from typing import Generic, TypeVar

T = TypeVar("T")


@dataclass(frozen=True)
class SurrogateMetrics:
    true_positives: int
    false_positives: int
    true_negatives: int
    false_negatives: int

    @property
    def recall(self) -> float:
        denominator = self.true_positives + self.false_negatives
        return self.true_positives / denominator if denominator else 1.0

    @property
    def false_positive_rate(self) -> float:
        denominator = self.false_positives + self.true_negatives
        return self.false_positives / denominator if denominator else 0.0


@dataclass(frozen=True)
class HybridSearchResult(Generic[T]):
    indices: list[int]
    surrogate_candidates: int
    verifier_calls: int
    modeled_quantum_queries: int | None
    complete: bool = False


def evaluate_surrogate(
    values: Sequence[T], surrogate: Callable[[T], bool], verifier: Callable[[T], bool]
) -> SurrogateMetrics:
    tp = fp = tn = fn = 0
    for value in values:
        predicted = surrogate(value)
        actual = verifier(value)
        tp += predicted and actual
        fp += predicted and not actual
        tn += not predicted and not actual
        fn += not predicted and actual
    return SurrogateMetrics(tp, fp, tn, fn)


def hybrid_surrogate_search(
    values: Sequence[T],
    surrogate: Callable[[T], bool],
    verifier: Callable[[T], bool],
    limit: int = 1,
    fallback: bool = False,
) -> HybridSearchResult[T]:
    if limit < 1:
        raise ValueError("limit must be positive")
    candidates = [i for i, value in enumerate(values) if surrogate(value)]
    result: list[int] = []
    verifier_calls = 0
    for index in candidates:
        verifier_calls += 1
        if verifier(values[index]):
            result.append(index)
            if len(result) == limit:
                break
    if fallback and len(result) < limit:
        rejected = set(candidates)
        for index, value in enumerate(values):
            if index in rejected:
                continue
            verifier_calls += 1
            if verifier(value):
                result.append(index)
                if len(result) == limit:
                    break
    return HybridSearchResult(result, len(candidates), verifier_calls, None, fallback or len(result) == limit)

