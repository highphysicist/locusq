from locusq.apps.biomed import (
    CaseEvent,
    CohortRecord,
    detect_growth,
    find_kmers,
    select_cohort,
)


def test_kmers_and_reverse_hits() -> None:
    assert find_kmers("AACCGGTT", {"AACC", "GGTT"}) == [(0, "AACC"), (4, "GGTT")]


def test_cohort_and_growth() -> None:
    records = [CohortRecord("a", 70), CohortRecord("b", 30)]
    assert select_cohort(records, lambda record: record.age >= 65) == ["a"]
    events = [
        CaseEvent(1, "r", frozenset({"x"})),
        CaseEvent(11, "r", frozenset({"x"})),
        CaseEvent(12, "r", frozenset({"x"})),
    ]
    signals = detect_growth(events, lambda event: "x" in event.features, 10)
    assert signals[0].growth == 1

