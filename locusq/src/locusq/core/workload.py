"""Explicit seconds-based amortization; no implicit query-to-time conversion."""
from dataclasses import dataclass
from math import isfinite

@dataclass(frozen=True)
class RuntimeModel:
    setup_seconds: float
    query_seconds: float
    update_seconds: float = 0
    def __post_init__(self):
        if any(not isfinite(v) or v<0 for v in vars(self).values()): raise ValueError('invalid runtime')
    def total(self,queries:int,updates:int=0):
        if queries<0 or updates<0: raise ValueError('invalid workload')
        return self.setup_seconds+queries*self.query_seconds+updates*self.update_seconds

def compare(classical,quantum,queries,updates=0):
    c=classical.total(queries,updates); q=quantum.total(queries,updates)
    return {'classical_seconds':c,'modeled_quantum_seconds':q,'winner':'quantum' if q<c else 'classical'}
