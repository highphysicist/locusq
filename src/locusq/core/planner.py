from __future__ import annotations

from dataclasses import dataclass
from math import ceil, log, pi, sqrt

from locusq.core.contracts import AccessModel, OutputContract, OutputKind
from locusq.core.resources import ResourceEstimate, address_qubits


@dataclass(frozen=True)
class CostModel:
    access_cost: float = 1.0
    predicate_cost: float = 1.0
    uncompute_cost: float = 1.0
    diffusion_cost: float = 1.0
    setup_cost: float = 0.0
    transfer_cost: float = 0.0
    output_cost_per_item: float = 1.0
    quantum_available: bool = True
    coherent_access: bool = True


@dataclass(frozen=True)
class ExecutionPlan:
    strategy: str
    estimated_cost: float
    resources: ResourceEstimate
    reason: str


class Planner:
    def candidates(
        self,
        size: int,
        estimated_matches: float,
        output: OutputContract,
        costs: CostModel,
        access_model: AccessModel = AccessModel.CLASSICAL_MEMORY,
    ) -> list[ExecutionPlan]:
        if size < 0 or estimated_matches < 0 or estimated_matches > size:
            raise ValueError("invalid population parameters")
        m = max(estimated_matches, 1.0)
        outputs = self._output_size(output, estimated_matches)
        classical_calls = size
        classical_cost = size * (costs.access_cost + costs.predicate_cost)
        plans = [
            ExecutionPlan(
                "classical_scan",
                classical_cost + outputs * costs.output_cost_per_item,
                ResourceEstimate(
                    oracle_calls=0,
                    classical_predicate_calls=classical_calls,
                    output_cost=outputs * costs.output_cost_per_item,
                ),
                "Always valid and charges complete predicate scan.",
            )
        ]
        if output.kind in {OutputKind.ONE, OutputKind.SAMPLE, OutputKind.EXISTS}:
            expected = min(size, size / m)
            plans.append(
                ExecutionPlan(
                    "classical_random_sampling",
                    expected * (costs.access_cost + costs.predicate_cost),
                    ResourceEstimate(0, ceil(expected)),
                    "Useful when the matching fraction is already large.",
                )
            )
        if not costs.quantum_available or not costs.coherent_access:
            return plans
        if access_model == AccessModel.CLASSICAL_MEMORY:
            setup_penalty = costs.setup_cost + size * costs.access_cost
            setup_reason = "Classical data loading is charged as linear setup."
        else:
            setup_penalty = costs.setup_cost
            setup_reason = "Coherent access is supplied by the declared access model."
        per_iteration = (
            costs.access_cost
            + costs.predicate_cost
            + costs.uncompute_cost
            + costs.diffusion_cost
        )
        if output.kind in {OutputKind.ONE, OutputKind.SAMPLE, OutputKind.EXISTS, OutputKind.TOP_K}:
            iterations = ceil((pi / 4) * sqrt(size / m)) if size else 0
            calls = iterations * max(1, outputs)
            qcost = setup_penalty + costs.transfer_cost + calls * per_iteration
            plans.append(
                ExecutionPlan(
                    "amplitude_amplification",
                    qcost + outputs * costs.output_cost_per_item,
                    ResourceEstimate(
                        oracle_calls=calls,
                        logical_qubits=address_qubits(size) + 1,
                        setup_cost=setup_penalty,
                        transfer_cost=costs.transfer_cost,
                        output_cost=outputs * costs.output_cost_per_item,
                    ),
                    setup_reason,
                )
            )
        if output.kind == OutputKind.ENUMERATE_ALL:
            calls = (
                ceil(2 * sqrt(size * estimated_matches))
                if estimated_matches
                else ceil(sqrt(size))
            )
            plans.append(
                ExecutionPlan(
                    "quantum_enumeration",
                    setup_penalty + calls * per_iteration + outputs * costs.output_cost_per_item,
                    ResourceEstimate(
                        oracle_calls=calls,
                        logical_qubits=address_qubits(size) + 1,
                        setup_cost=setup_penalty,
                        output_cost=outputs * costs.output_cost_per_item,
                    ),
                    "Output-sensitive all-match enumeration; output cost is unavoidable.",
                )
            )
        if output.kind in {OutputKind.COUNT, OutputKind.AGGREGATE}:
            calls = ceil(log(2 / (1 - output.confidence)) / output.additive_error)
            plans.append(
                ExecutionPlan(
                    "amplitude_estimation",
                    setup_penalty + calls * per_iteration,
                    ResourceEstimate(
                        oracle_calls=calls,
                        logical_qubits=address_qubits(size) + 2,
                        setup_cost=setup_penalty,
                    ),
                    "Models additive-error amplitude estimation, including access setup.",
                )
            )
        return plans

    def choose(
        self,
        size: int,
        estimated_matches: float,
        output: OutputContract,
        costs: CostModel,
        access_model: AccessModel = AccessModel.CLASSICAL_MEMORY,
    ) -> ExecutionPlan:
        plans = self.candidates(size, estimated_matches, output, costs, access_model)
        return min(plans, key=lambda plan: plan.estimated_cost)

    @staticmethod
    def _output_size(output: OutputContract, estimated_matches: float) -> int:
        if output.kind == OutputKind.ENUMERATE_ALL:
            return ceil(estimated_matches)
        if output.kind in {
            OutputKind.ONE,
            OutputKind.EXISTS,
            OutputKind.COUNT,
            OutputKind.AGGREGATE,
        }:
            return 1
        return min(output.limit, max(1, ceil(estimated_matches)))
