import numpy as np
import pytest

from locusq.apps.biomed import find_kmers
from locusq.apps.cs import ArrayAdapter
from locusq.apps.security import Event, EventAnalyzer
from locusq.apps.vision import FeatureMatcher
from locusq.backends import AnalyticBackend
from locusq.core.contracts import OutputContract, OutputKind


@pytest.mark.integration
def test_domains_share_search_semantics() -> None:
    problem = ArrayAdapter(list(range(16))).problem(
        lambda value: value in {3, 7, 11, 15}, OutputContract(OutputKind.SAMPLE, limit=2)
    )
    estimate = AnalyticBackend().analyze(problem)  # type: ignore[arg-type]
    assert estimate.matches == 4
    assert find_kmers("AAAAAC", {"AAA"}) == [(0, "AAA"), (1, "AAA"), (2, "AAA")]
    assert EventAnalyzer([Event("a", 0, "x")]).aggregate(lambda _: True).matches == 1
    assert FeatureMatcher(np.asarray([[1.0]])).match(np.asarray([[1.0]]))[0].distance == 0
