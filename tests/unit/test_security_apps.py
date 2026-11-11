from locusq.apps.security import Event, EventAnalyzer


def test_event_aggregate() -> None:
    events = [Event("1", 0, "a", {"risk": 1}), Event("2", 1, "b", {"risk": 0})]
    analyzer = EventAnalyzer(events)
    aggregate = analyzer.aggregate(lambda event: event.attributes["risk"] == 1)
    assert aggregate.matches == 1
    assert aggregate.prevalence == 0.5
    assert analyzer.alert(lambda event: event.attributes["risk"] == 1, 0.5)

