from __future__ import annotations

from dataclasses import dataclass

import numpy as np
from numpy.typing import NDArray


def _normalize(vector: NDArray[np.float64]) -> NDArray[np.float64]:
    norm = float(np.linalg.norm(vector))
    if norm == 0:
        raise ValueError("zero vector cannot be normalized")
    return vector / norm


@dataclass
class VectorStore:
    vectors: NDArray[np.float64]
    payloads: list[object]

    def __post_init__(self) -> None:
        self.vectors = np.asarray(self.vectors, dtype=float)
        if self.vectors.ndim != 2 or len(self.vectors) != len(self.payloads):
            raise ValueError("vectors must be a matrix aligned with payloads")
        norms = np.linalg.norm(self.vectors, axis=1)
        if np.any(norms == 0):
            raise ValueError("zero vectors are unsupported")
        self.vectors = self.vectors / norms[:, None]

    def similarities(self, query: NDArray[np.float64]) -> NDArray[np.float64]:
        normalized = _normalize(np.asarray(query, dtype=float))
        if normalized.shape != (self.vectors.shape[1],):
            raise ValueError("query dimension mismatch")
        return self.vectors @ normalized

    def threshold(self, query: NDArray[np.float64], minimum: float) -> list[int]:
        return np.flatnonzero(self.similarities(query) >= minimum).tolist()

    def top_k(self, query: NDArray[np.float64], k: int) -> list[int]:
        if not 0 <= k <= len(self.payloads):
            raise ValueError("invalid k")
        scores = self.similarities(query)
        return np.argsort(-scores, kind="stable")[:k].tolist()

