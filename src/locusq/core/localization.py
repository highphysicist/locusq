from __future__ import annotations

from dataclasses import dataclass, field
from math import sqrt, log
from time import time


@dataclass
class RegionEstimate:
    region_id: str
    start: int
    stop: int
    estimated_matches: float = 0.0
    lower_matches: float = 0.0
    upper_matches: float = 0.0
    observations: int = 0
    access_cost: float = 1.0
    oracle_cost: float = 1.0
    updated_at: float = field(default_factory=time)
    tags: dict[str, str] = field(default_factory=dict)

    @property
    def size(self) -> int:
        return max(0, self.stop - self.start)

    @property
    def density(self) -> float:
        return self.estimated_matches / self.size if self.size else 0.0

    @property
    def quantum_find_cost(self) -> float:
        if self.estimated_matches <= 0:
            return sqrt(self.size) * (self.access_cost + self.oracle_cost)
        return sqrt(self.size / self.estimated_matches) * (
            self.access_cost + self.oracle_cost
        )


class LocalizationIndex:
    def __init__(self) -> None:
        self._regions: dict[str, RegionEstimate] = {}

    def upsert(self, estimate: RegionEstimate) -> None:
        if estimate.stop < estimate.start:
            raise ValueError("region stop precedes start")
        if estimate.observations == 0:
            estimate.lower_matches = 0.0
            estimate.upper_matches = float(estimate.size)
        self._regions[estimate.region_id] = estimate

    def observe(self, region_id: str, matches: int, examined: int) -> RegionEstimate:
        if examined < 0 or matches < 0 or matches > examined:
            raise ValueError("invalid observation")
        region = self._regions[region_id]
        previous_n = region.observations
        previous_rate = region.density
        total_n = previous_n + examined
        rate = (
            (previous_rate * previous_n + matches) / total_n if total_n else previous_rate
        )
        region.observations = total_n
        region.estimated_matches = rate * region.size
        radius = sqrt(log(40) / (2 * total_n)) if total_n else 1.0
        region.lower_matches = max(0.0, (rate - radius) * region.size)
        region.upper_matches = min(float(region.size), (rate + radius) * region.size)
        region.updated_at = time()
        return region

    def get(self, region_id: str) -> RegionEstimate:
        return self._regions[region_id]

    def ranked(self) -> list[RegionEstimate]:
        return sorted(
            self._regions.values(), key=lambda region: (region.quantum_find_cost, -region.density)
        )

    def __len__(self) -> int:
        return len(self._regions)

