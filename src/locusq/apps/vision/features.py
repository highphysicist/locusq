from __future__ import annotations

from dataclasses import dataclass

import numpy as np
from numpy.typing import NDArray


@dataclass(frozen=True)
class Match:
    query_index: int
    train_index: int
    distance: float


class FeatureMatcher:
    def __init__(self, train_descriptors: NDArray[np.float64]) -> None:
        self.train = np.asarray(train_descriptors, dtype=float)
        if self.train.ndim != 2:
            raise ValueError("descriptors must be a matrix")

    def match(self, query_descriptors: NDArray[np.float64]) -> list[Match]:
        queries = np.asarray(query_descriptors, dtype=float)
        if queries.ndim != 2 or queries.shape[1] != self.train.shape[1]:
            raise ValueError("descriptor dimension mismatch")
        if len(self.train) == 0:
            return []
        result: list[Match] = []
        for i, query in enumerate(queries):
            distances = np.linalg.norm(self.train - query, axis=1)
            j = int(np.argmin(distances))
            result.append(Match(i, j, float(distances[j])))
        return result

    def radius(self, query: NDArray[np.float64], maximum_distance: float) -> list[int]:
        distances = np.linalg.norm(self.train - np.asarray(query, dtype=float), axis=1)
        return np.flatnonzero(distances <= maximum_distance).tolist()

