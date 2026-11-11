from __future__ import annotations

from collections.abc import Callable, Sequence
from dataclasses import dataclass, field
from enum import Enum
from typing import Any, Generic, TypeVar

T = TypeVar("T")


class AccessModel(str, Enum):
    GENERATED = "generated"
    CLASSICAL_MEMORY = "classical_memory"
    QROM = "qrom"
    QRAM = "qram"
    COMPRESSED = "compressed"


class OutputKind(str, Enum):
    EXISTS = "exists"
    ONE = "one"
    SAMPLE = "sample"
    TOP_K = "top_k"
    COUNT = "count"
    AGGREGATE = "aggregate"
    COMPACT_DESCRIPTION = "compact_description"
    QUANTUM_STATE = "quantum_state"
    ENUMERATE_ALL = "enumerate_all"


@dataclass(frozen=True)
class OutputContract:
    kind: OutputKind
    limit: int = 1
    additive_error: float = 0.01
    confidence: float = 0.95

    def __post_init__(self) -> None:
        if self.limit < 1:
            raise ValueError("limit must be positive")
        if not 0 < self.additive_error <= 1:
            raise ValueError("additive_error must be in (0, 1]")
        if not 0 < self.confidence < 1:
            raise ValueError("confidence must be in (0, 1)")


@dataclass
class SearchProblem(Generic[T]):
    size: int
    accessor: Callable[[int], T]
    predicate: Callable[[T], bool]
    output: OutputContract = field(
        default_factory=lambda: OutputContract(OutputKind.ONE)
    )
    access_model: AccessModel = AccessModel.CLASSICAL_MEMORY
    name: str = "search"
    score: Callable[[T], float] | None = None
    metadata: dict[str, Any] = field(default_factory=dict)

    def __post_init__(self) -> None:
        if self.size < 0:
            raise ValueError("size must be non-negative")

    @classmethod
    def from_sequence(
        cls,
        values: Sequence[T],
        predicate: Callable[[T], bool],
        **kwargs: Any,
    ) -> SearchProblem[T]:
        return cls(size=len(values), accessor=values.__getitem__, predicate=predicate, **kwargs)

    def evaluate(self, index: int) -> bool:
        if not 0 <= index < self.size:
            raise IndexError(index)
        return self.predicate(self.accessor(index))

    def matching_indices(self) -> list[int]:
        return [i for i in range(self.size) if self.evaluate(i)]

