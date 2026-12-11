import pytest

from locusq.core.contracts import OutputContract, OutputKind, SearchProblem


def test_sequence_problem_finds_matches() -> None:
    problem = SearchProblem.from_sequence([1, 2, 3, 4], lambda value: value % 2 == 0)
    assert problem.matching_indices() == [1, 3]


def test_output_contract_rejects_invalid_confidence() -> None:
    with pytest.raises(ValueError):
        OutputContract(OutputKind.COUNT, confidence=1.0)

