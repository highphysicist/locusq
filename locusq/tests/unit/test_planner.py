from locusq.core.contracts import AccessModel, OutputContract, OutputKind
from locusq.core.planner import CostModel, Planner


def test_planner_charges_classical_loading() -> None:
    planner = Planner()
    plans = planner.candidates(
        10_000,
        10,
        OutputContract(OutputKind.ONE),
        CostModel(quantum_available=True, coherent_access=True),
        AccessModel.CLASSICAL_MEMORY,
    )
    quantum = next(plan for plan in plans if plan.strategy == "amplitude_amplification")
    assert quantum.resources.setup_cost == 10_000


def test_planner_can_choose_quantum_with_persistent_qram() -> None:
    planner = Planner()
    plan = planner.choose(
        1_000_000,
        10,
        OutputContract(OutputKind.ONE),
        CostModel(access_cost=0.01, predicate_cost=10, coherent_access=True),
        AccessModel.QRAM,
        exact_matches=10,
    )
    assert plan.strategy == "amplitude_amplification"


def test_enumeration_charges_outputs() -> None:
    plans = Planner().candidates(
        1000,
        100,
        OutputContract(OutputKind.ENUMERATE_ALL),
        CostModel(output_cost_per_item=3),
        AccessModel.QRAM,
        exact_matches=100,
    )
    quantum = next(plan for plan in plans if plan.strategy == "classical_scan")
    assert quantum.resources.output_cost == 300

