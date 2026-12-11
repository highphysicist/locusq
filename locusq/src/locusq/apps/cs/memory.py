from __future__ import annotations

from dataclasses import dataclass, field
from time import time

import numpy as np
from numpy.typing import NDArray

from locusq.apps.cs.vector_store import VectorStore


@dataclass(frozen=True)
class MemoryRecord:
    content: str
    embedding: NDArray[np.float64]
    tags: frozenset[str] = field(default_factory=frozenset)
    timestamp: float = field(default_factory=time)
    provenance: str = "user"


class AgentMemory:
    def __init__(self) -> None:
        self.records: list[MemoryRecord] = []

    def add(self, record: MemoryRecord) -> int:
        self.records.append(record)
        return len(self.records) - 1

    def retrieve(
        self,
        query: NDArray[np.float64],
        k: int = 5,
        required_tags: set[str] | None = None,
    ) -> list[MemoryRecord]:
        required = required_tags or set()
        eligible = [record for record in self.records if required <= record.tags]
        if not eligible:
            return []
        store = VectorStore(np.vstack([record.embedding for record in eligible]), list(eligible))
        return [eligible[i] for i in store.top_k(query, min(k, len(eligible)))]

