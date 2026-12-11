from __future__ import annotations

import argparse
import json

import numpy as np

from locusq.apps.cs import VectorStore
from locusq.core.contracts import AccessModel, OutputContract, OutputKind
from locusq.core.planner import CostModel, Planner
from locusq.kernels.quantum import analyze_grover


def _plan(args: argparse.Namespace) -> None:
    output = OutputContract(OutputKind(args.output), limit=args.outputs)
    planner = Planner()
    costs = CostModel(
        setup_cost=args.setup_cost,
        transfer_cost=args.transfer_cost,
        quantum_available=not args.classical_only,
        coherent_access=args.assume_coherent,
    )
    plans = planner.candidates(
        args.size,
        args.matches,
        output,
        costs,
        AccessModel(args.access),
        exact_matches=args.exact_matches,
    )
    report = [
        {"strategy": plan.strategy, "cost": plan.estimated_cost, "reason": plan.reason}
        for plan in plans
    ]
    print(json.dumps(report, indent=2))


def _demo(_: argparse.Namespace) -> None:
    vectors = np.asarray([[1.0, 0.0], [0.8, 0.2], [0.0, 1.0], [-1.0, 0.0]])
    store = VectorStore(vectors, ["alpha", "near-alpha", "beta", "opposite"])
    matching = store.threshold(np.asarray([1.0, 0.0]), 0.9)
    estimate = analyze_grover(len(store.payloads), len(matching))
    print(json.dumps({"matching_indices": matching, "grover": estimate.__dict__}, indent=2))


def build_parser() -> argparse.ArgumentParser:
    parser = argparse.ArgumentParser(prog="locusq")
    commands = parser.add_subparsers(dest="command", required=True)
    demo = commands.add_parser("demo", help="run a vector localization demonstration")
    demo.set_defaults(handler=_demo)
    plan = commands.add_parser("plan", help="compare modeled search plans")
    plan.add_argument("--size", type=int, required=True)
    plan.add_argument("--matches", type=float, required=True)
    plan.add_argument("--outputs", type=int, default=1)
    plan.add_argument("--output", choices=[kind.value for kind in OutputKind], default="one")
    plan.add_argument("--access", choices=[model.value for model in AccessModel], default="qram")
    plan.add_argument("--setup-cost", type=float, default=0.0)
    plan.add_argument("--transfer-cost", type=float, default=0.0)
    plan.add_argument("--classical-only", action="store_true")
    plan.add_argument("--assume-coherent", action="store_true")
    plan.add_argument("--exact-matches", type=int)
    plan.set_defaults(handler=_plan)
    return parser


def main() -> None:
    args = build_parser().parse_args()
    args.handler(args)


if __name__ == "__main__":
    main()

