from __future__ import annotations

from collections import defaultdict
from collections.abc import Callable, Hashable, Sequence
from dataclasses import dataclass
from typing import Generic, TypeVar

from locusq.core.contracts import OutputContract, OutputKind, SearchProblem

T = TypeVar("T")
K = TypeVar("K", bound=Hashable)


@dataclass
class ArrayAdapter(Generic[T]):
    values: Sequence[T]

    def problem(
        self,
        predicate: Callable[[T], bool],
        output: OutputContract | None = None,
    ) -> SearchProblem[T]:
        return SearchProblem.from_sequence(
            self.values,
            predicate,
            output=output or OutputContract(OutputKind.ONE),
            name="array_search",
        )


class HashBucketIndex(Generic[K, T]):
    def __init__(self, bucket_count: int = 64) -> None:
        if bucket_count < 1:
            raise ValueError("bucket_count must be positive")
        self.bucket_count = bucket_count
        self._buckets: dict[int, list[tuple[K, T]]] = defaultdict(list)

    def insert(self, key: K, value: T) -> None:
        self._buckets[hash(key) % self.bucket_count].append((key, value))

    def bucket(self, key: K) -> list[tuple[K, T]]:
        return list(self._buckets[hash(key) % self.bucket_count])

    def lookup_problem(self, key: K) -> SearchProblem[tuple[K, T]]:
        candidates = self.bucket(key)
        return SearchProblem.from_sequence(
            candidates,
            lambda item: item[0] == key,
            name="hash_collision_chain",
        )

