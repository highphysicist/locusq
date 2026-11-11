from __future__ import annotations

from collections.abc import Callable
from dataclasses import dataclass
from typing import Generic, TypeVar

T = TypeVar("T")


@dataclass(frozen=True)
class OracleCost:
    logical_qubits: int
    depth: int
    t_count: int = 0
    ancillas: int = 0


@dataclass
class PredicateOracle(Generic[T]):
    predicate: Callable[[T], bool]
    cost: OracleCost
    name: str = "predicate"

    def __call__(self, value: T) -> bool:
        return self.predicate(value)

