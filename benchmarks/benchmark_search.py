from __future__ import annotations

import argparse
import json
from dataclasses import asdict, dataclass
from time import perf_counter

from locusq.core.contracts import AccessModel, OutputContract, OutputKind
from locusq.core.planner import CostModel, Planner
from locusq.kernels.classical import linear_enumerate
from locusq.kernels.quantum import analyze_grover


@dataclass(frozen=True)
class BenchmarkRecord:
    population: int
    matches: int
    repeats: int
    classical_seconds: float
    classical_predicate_calls: int
    grover_iterations: int
    grover_success_probability: float
    selected_strategy: str
    selected_estimated_cost: float


def run(population: int, matches: int, repeats: int) -> BenchmarkRecord:
    if population < 1 or not 0 <= matches <= population or repeats < 1:
        raise ValueError("require population >= 1, 0 <= matches <= population, repeats >= 1")
    values = [1 if i < matches else 0 for i in range(population)]
    elapsed = 0.0
    calls = 0
    for _ in range(repeats):
        started = perf_counter()
        linear_enumerate(values, bool)
        elapsed += perf_counter() - started
        calls += population
    grover = analyze_grover(population, matches)
    plan = Planner().choose(
        population,
        matches,
        OutputContract(OutputKind.ONE),
        CostModel(setup_cost=0.0),
        AccessModel.QRAM,
    )
    return BenchmarkRecord(
        population,
        matches,
        repeats,
        elapsed,
        calls,
        grover.iterations,
        grover.success_probability,
        plan.strategy,
        plan.estimated_cost,
    )


def main() -> None:
    parser = argparse.ArgumentParser(description="Compare measured scan cost to Grover estimates")
    parser.add_argument("--population", type=int, default=100_000)
    parser.add_argument("--matches", type=int, default=100)
    parser.add_argument("--repeats", type=int, default=5)
    args = parser.parse_args()
    print(json.dumps(asdict(run(args.population, args.matches, args.repeats)), indent=2))


if __name__ == "__main__":
    main()
