"""Finite-budget ideal amplification, with explicit verification."""
from dataclasses import dataclass
from math import ceil, log, log1p, sqrt
from random import Random
import numpy as np
from locusq.kernels.quantum import analyze_grover

@dataclass(frozen=True)
class Budget:
    iterations: int
    attempts: int
    failure_bound: float
    randomized: bool = False

    @property
    def phase_calls(self):
        return self.iterations * self.attempts


def budget(n: int, m: int | None, confidence: float) -> Budget:
    if n < 0 or (m is not None and (not isinstance(m, int) or not 0 <= m <= n)) or not 0 < confidence < 1:
        raise ValueError('invalid search parameters')
    if n == 0 or m == 0:
        return Budget(0, 0, 0)
    if m is None:
        # Half uniform trials, half random Grover lengths in [0,L).
        # For p <= 1/2, average success >= 1/4; otherwise uniform succeeds >= 1/2.
        L = ceil(sqrt(n))
        r = ceil(log(1-confidence)/log(7/8))
        return Budget(L-1, r, (7/8)**r, True)
    g = analyze_grover(n,m)
    p = g.success_probability
    r = 1 if p >= 1 else ceil(log(1-confidence)/log1p(-p))
    return Budget(g.iterations,r,(1-p)**r)


def statevector(n, predicate, iterations, initial=None):
    if not 0 < n <= 65536 or iterations < 0:
        raise ValueError('invalid simulation size or iterations')
    a = np.ones(n)/sqrt(n) if initial is None else np.asarray(initial, dtype=complex).copy()
    if a.shape != (n,) or not np.isclose(np.linalg.norm(a),1):
        raise ValueError('invalid initial state')
    s = a.copy()
    calls = 0
    for _ in range(iterations):
        for i in range(n):
            if predicate(i): a[i] *= -1
            calls += 1
        a = 2*s*np.vdot(s,a)-a
    return a, calls

@dataclass(frozen=True)
class SearchRun:
    witness: int | None
    attempts: int
    phase_calls: int
    simulator_predicate_calls: int
    failure_bound: float


def verified_search(n, predicate, confidence=.95, exact_matches=None, seed=None):
    b = budget(n,exact_matches,confidence)
    rng = Random(seed)
    calls = phases = 0
    for attempt in range(b.attempts):
        j = (rng.randrange(b.iterations+1) if rng.random()<.5 else 0) if b.randomized else b.iterations
        a,c = statevector(n,predicate,j)
        calls += c+1
        phases += j
        i = rng.choices(range(n),weights=np.abs(a)**2,k=1)[0]
        if predicate(i): return SearchRun(i,attempt+1,phases,calls,b.failure_bound)
    return SearchRun(None,b.attempts,phases,calls,b.failure_bound)
