from __future__ import annotations

from collections import Counter
from collections.abc import Callable
from dataclasses import dataclass, field


@dataclass(frozen=True)
class Event:
    event_id: str
    timestamp: int
    source: str
    attributes: dict[str, object] = field(default_factory=dict)


@dataclass(frozen=True)
class RiskAggregate:
    matches: int
    total: int
    by_source: dict[str, int]

    @property
    def prevalence(self) -> float:
        return self.matches / self.total if self.total else 0.0


class EventAnalyzer:
    def __init__(self, events: list[Event]) -> None:
        self.events = events

    def aggregate(self, predicate: Callable[[Event], bool]) -> RiskAggregate:
        matches = [event for event in self.events if predicate(event)]
        sources = dict(Counter(event.source for event in matches))
        return RiskAggregate(len(matches), len(self.events), sources)

    def alert(self, predicate: Callable[[Event], bool], prevalence_threshold: float) -> bool:
        if not 0 <= prevalence_threshold <= 1:
            raise ValueError("threshold must be in [0, 1]")
        return self.aggregate(predicate).prevalence >= prevalence_threshold

