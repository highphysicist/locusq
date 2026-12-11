from __future__ import annotations

import numpy as np

from locusq.apps.biomed import CaseEvent, detect_growth, find_kmers
from locusq.apps.cs import AgentMemory, MemoryRecord
from locusq.apps.security import Event, EventAnalyzer
from locusq.apps.vision import FeatureMatcher, PointCloudIndex


def main() -> None:
    print("k-mers:", find_kmers("AACCGGTTAACC", {"AACC", "GGTT"}))
    cases = [
        CaseEvent(1, "north", frozenset({"fever"})),
        CaseEvent(11, "north", frozenset({"fever"})),
        CaseEvent(12, "north", frozenset({"fever"})),
    ]
    print("growth:", detect_growth(cases, lambda event: "fever" in event.features, 10))

    memory = AgentMemory()
    memory.add(MemoryRecord("vision plan", np.asarray([1.0, 0.0]), frozenset({"cv"})))
    memory.add(MemoryRecord("genomics plan", np.asarray([0.0, 1.0]), frozenset({"bio"})))
    print("memory:", memory.retrieve(np.asarray([0.9, 0.1]), required_tags={"cv"}))

    events = [Event("1", 0, "gateway", {"failed": True}), Event("2", 1, "api", {})]
    print("events:", EventAnalyzer(events).aggregate(lambda e: bool(e.attributes.get("failed"))))

    matcher = FeatureMatcher(np.asarray([[0.0, 0.0], [2.0, 2.0]]))
    print("features:", matcher.match(np.asarray([[0.1, 0.1]])))
    cloud = PointCloudIndex(np.asarray([[0.0, 0.0, 0.0], [5.0, 5.0, 5.0]]))
    print("point:", cloud.nearest(np.asarray([0.2, 0.0, 0.0])))


if __name__ == "__main__":
    main()
