from __future__ import annotations

from dataclasses import dataclass

from locusq.core.contracts import SearchProblem
from locusq.kernels.quantum import GroverEstimate, analyze_grover


@dataclass
class AnalyticBackend:
    exact_scan_limit: int = 1_000_000

    def analyze(self, problem: SearchProblem[object]) -> GroverEstimate:
        if problem.size > self.exact_scan_limit:
            raise ValueError("exact analytic scan exceeds configured limit")
        matches = sum(problem.evaluate(i) for i in range(problem.size))
        return analyze_grover(problem.size, matches)

