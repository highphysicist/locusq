from __future__ import annotations

from dataclasses import dataclass

import numpy as np
from numpy.typing import NDArray


@dataclass(frozen=True)
class GaussianPrimitive:
    center: NDArray[np.float64]
    radius: float
    opacity: float = 1.0


def ray_candidates(
    origin: NDArray[np.float64],
    direction: NDArray[np.float64],
    gaussians: list[GaussianPrimitive],
    minimum_opacity: float = 0.0,
) -> list[int]:
    origin = np.asarray(origin, dtype=float)
    direction = np.asarray(direction, dtype=float)
    norm = float(np.linalg.norm(direction))
    if norm == 0:
        raise ValueError("ray direction cannot be zero")
    direction = direction / norm
    candidates: list[int] = []
    for i, gaussian in enumerate(gaussians):
        if gaussian.opacity < minimum_opacity or gaussian.radius < 0:
            continue
        offset = np.asarray(gaussian.center, dtype=float) - origin
        along = float(offset @ direction)
        if along < 0:
            continue
        closest = origin + along * direction
        if float(np.linalg.norm(np.asarray(gaussian.center) - closest)) <= gaussian.radius:
            candidates.append(i)
    return candidates
