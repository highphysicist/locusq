from __future__ import annotations

from dataclasses import dataclass
from math import asin, ceil, log, pi, sin, sqrt
from random import Random


@dataclass(frozen=True)
class GroverEstimate:
    population: int
    matches: int
    iterations: int
    success_probability: float


def grover_iterations(population: int, matches: int) -> int:
    if population < 0 or matches < 0 or matches > population:
        raise ValueError("invalid population")
    if population == 0 or matches == 0:
        return 0
    theta = asin(sqrt(matches / population))
    return max(0, round(pi / (4 * theta) - 0.5))


def grover_success_probability(population: int, matches: int, iterations: int) -> float:
    if population < 0 or matches < 0 or matches > population or iterations < 0:
        raise ValueError("invalid parameters")
    if population == 0 or matches == 0:
        return 0.0
    theta = asin(sqrt(matches / population))
    return sin((2 * iterations + 1) * theta) ** 2


def analyze_grover(population: int, matches: int) -> GroverEstimate:
    iterations = grover_iterations(population, matches)
    return GroverEstimate(
        population,
        matches,
        iterations,
        grover_success_probability(population, matches, iterations),
    )


def ideal_marked_sample(
    matching_indices: list[int], population: int, seed: int | None = None
) -> int | None:
    if any(i < 0 or i >= population for i in matching_indices):
        raise ValueError("matching index outside population")
    if not matching_indices:
        return None
    return Random(seed).choice(matching_indices)


def enumeration_query_bound(population: int, matches: int) -> int:
    if population < 0 or matches < 0 or matches > population:
        raise ValueError("invalid population")
    return ceil(2 * sqrt(population * matches)) if matches else ceil(sqrt(population))


def amplitude_estimation_query_bound(additive_error: float, confidence: float = 0.95) -> int:
    if not 0 < additive_error <= 1 or not 0 < confidence < 1:
        raise ValueError("invalid accuracy parameters")
    return ceil(pi / additive_error * max(1.0, -log(1 - confidence)))



# Compatibility alias: this is not a circuit simulation.
simulate_grover_sample = ideal_marked_sample
