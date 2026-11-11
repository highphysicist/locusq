from __future__ import annotations

import numpy as np
from numpy.typing import NDArray


class PointCloudIndex:
    def __init__(self, points: NDArray[np.float64]) -> None:
        self.points = np.asarray(points, dtype=float)
        if self.points.ndim != 2 or self.points.shape[1] != 3:
            raise ValueError("point cloud must be Nx3")

    def nearest(self, query: NDArray[np.float64]) -> tuple[int, float]:
        if len(self.points) == 0:
            raise ValueError("empty point cloud")
        distances = np.linalg.norm(self.points - np.asarray(query, dtype=float), axis=1)
        index = int(np.argmin(distances))
        return index, float(distances[index])

    def radius(self, query: NDArray[np.float64], radius: float) -> list[int]:
        distances = np.linalg.norm(self.points - np.asarray(query, dtype=float), axis=1)
        return np.flatnonzero(distances <= radius).tolist()

