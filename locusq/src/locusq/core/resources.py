from __future__ import annotations

from dataclasses import dataclass
from math import ceil, log2


@dataclass(frozen=True)
class ResourceEstimate:
    oracle_calls: int
    classical_predicate_calls: int = 0
    logical_qubits: int | None = None
    circuit_depth: int | None = None
    t_count: int | None = None
    setup_cost: float = 0.0
    transfer_cost: float = 0.0
    output_cost: float = 0.0


def address_qubits(size: int) -> int:
    if size <= 1:
        return 1
    return ceil(log2(size))

