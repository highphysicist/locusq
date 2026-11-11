from __future__ import annotations

from dataclasses import dataclass
from math import ceil, log2


@dataclass(frozen=True)
class ResourceEstimate:
    oracle_calls: int
    classical_predicate_calls: int = 0
    logical_qubits: int = 0
    circuit_depth: int = 0
    t_count: int = 0
    setup_cost: float = 0.0
    transfer_cost: float = 0.0
    output_cost: float = 0.0

    @property
    def modeled_total(self) -> float:
        return (
            self.oracle_calls
            + self.classical_predicate_calls
            + self.setup_cost
            + self.transfer_cost
            + self.output_cost
        )


def address_qubits(size: int) -> int:
    if size <= 1:
        return 1
    return ceil(log2(size))

