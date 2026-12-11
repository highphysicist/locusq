from __future__ import annotations

from collections.abc import Callable, Iterable, Sequence
from typing import TypeVar

T = TypeVar("T")


def linear_find(values: Sequence[T], predicate: Callable[[T], bool]) -> int | None:
    return next((i for i, value in enumerate(values) if predicate(value)), None)


def linear_enumerate(values: Sequence[T], predicate: Callable[[T], bool]) -> list[int]:
    return [i for i, value in enumerate(values) if predicate(value)]


def linear_count(values: Iterable[T], predicate: Callable[[T], bool]) -> int:
    return sum(predicate(value) for value in values)


def top_k_indices(values: Sequence[T], score: Callable[[T], float], k: int) -> list[int]:
    if k < 0:
        raise ValueError("k must be non-negative")
    return sorted(range(len(values)), key=lambda i: score(values[i]), reverse=True)[:k]

