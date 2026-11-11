from __future__ import annotations

from typing import Any


def build_marked_state_oracle(marked_bitstrings: list[str]) -> Any:
    try:
        from qiskit.circuit.library import DiagonalGate
    except ImportError as exc:
        raise RuntimeError("Install locusq[qiskit]") from exc
    if not marked_bitstrings:
        raise ValueError("at least one marked state is required")
    width = len(marked_bitstrings[0])
    if any(len(bits) != width or set(bits) - {"0", "1"} for bits in marked_bitstrings):
        raise ValueError("marked states must be equal-width bitstrings")
    marked = {int(bits, 2) for bits in marked_bitstrings}
    diagonal = [-1 if i in marked else 1 for i in range(2**width)]
    return DiagonalGate(diagonal)
