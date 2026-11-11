from __future__ import annotations

from collections.abc import Callable
from dataclasses import dataclass, field


@dataclass(frozen=True)
class CohortRecord:
    record_id: str
    age: int
    codes: frozenset[str] = field(default_factory=frozenset)
    measurements: dict[str, float] = field(default_factory=dict)


def select_cohort(
    records: list[CohortRecord], predicate: Callable[[CohortRecord], bool]
) -> list[str]:
    return [record.record_id for record in records if predicate(record)]

