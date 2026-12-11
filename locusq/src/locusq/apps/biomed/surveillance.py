from __future__ import annotations

from collections import defaultdict
from collections.abc import Callable
from dataclasses import dataclass


@dataclass(frozen=True)
class CaseEvent:
    timestamp: int
    region: str
    features: frozenset[str]


@dataclass(frozen=True)
class WindowSignal:
    region: str
    previous_count: int
    current_count: int
    growth: int


def detect_growth(
    events: list[CaseEvent],
    classifier: Callable[[CaseEvent], bool],
    split_timestamp: int,
    minimum_growth: int = 1,
) -> list[WindowSignal]:
    previous: dict[str, int] = defaultdict(int)
    current: dict[str, int] = defaultdict(int)
    for event in events:
        if not classifier(event):
            continue
        target = previous if event.timestamp < split_timestamp else current
        target[event.region] += 1
    regions = previous.keys() | current.keys()
    signals = [
        WindowSignal(region, previous[region], current[region], current[region] - previous[region])
        for region in regions
        if current[region] - previous[region] >= minimum_growth
    ]
    return sorted(signals, key=lambda signal: (-signal.growth, signal.region))

