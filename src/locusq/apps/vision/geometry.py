from __future__ import annotations

from dataclasses import dataclass

import numpy as np
from numpy.typing import NDArray


@dataclass(frozen=True)
class HomographyResult:
    matrix: NDArray[np.float64]
    inliers: NDArray[np.bool_]
    iterations: int


def _homography(source: NDArray[np.float64], target: NDArray[np.float64]) -> NDArray[np.float64]:
    if source.shape != target.shape or source.shape[0] < 4 or source.shape[1] != 2:
        raise ValueError("need at least four aligned 2D correspondences")
    rows: list[list[float]] = []
    rhs: list[float] = []
    for (x, y), (u, v) in zip(source, target, strict=True):
        rows.extend(
            [
                [x, y, 1, 0, 0, 0, -u * x, -u * y],
                [0, 0, 0, x, y, 1, -v * x, -v * y],
            ]
        )
        rhs.extend([u, v])
    h, *_ = np.linalg.lstsq(np.asarray(rows), np.asarray(rhs), rcond=None)
    return np.append(h, 1.0).reshape(3, 3)


def _errors(
    matrix: NDArray[np.float64],
    source: NDArray[np.float64],
    target: NDArray[np.float64],
) -> NDArray[np.float64]:
    homogeneous = np.column_stack([source, np.ones(len(source))])
    projected = (matrix @ homogeneous.T).T
    denominators = projected[:, 2]
    if np.any(np.isclose(denominators, 0)):
        return np.full(len(source), np.inf)
    projected = projected[:, :2] / denominators[:, None]
    return np.linalg.norm(projected - target, axis=1)


def ransac_homography(
    source: NDArray[np.float64],
    target: NDArray[np.float64],
    threshold: float = 2.0,
    iterations: int = 200,
    seed: int = 0,
) -> HomographyResult:
    source = np.asarray(source, dtype=float)
    target = np.asarray(target, dtype=float)
    if source.shape != target.shape or source.ndim != 2 or source.shape[1] != 2 or len(source) < 4:
        raise ValueError("source and target must be aligned Nx2 arrays with N >= 4")
    rng = np.random.default_rng(seed)
    best = np.zeros(len(source), dtype=bool)
    best_matrix = np.eye(3)
    for _ in range(iterations):
        chosen = rng.choice(len(source), 4, replace=False)
        try:
            candidate = _homography(source[chosen], target[chosen])
        except np.linalg.LinAlgError:
            continue
        inliers = _errors(candidate, source, target) <= threshold
        if int(inliers.sum()) > int(best.sum()):
            best = inliers
            best_matrix = candidate
    if int(best.sum()) >= 4:
        best_matrix = _homography(source[best], target[best])
        best = _errors(best_matrix, source, target) <= threshold
    return HomographyResult(best_matrix, best, iterations)

