"""Exact classical output contracts and bounded-error simulated enumeration."""
from random import Random
from locusq.core.contracts import OutputKind
from locusq.kernels.reliable import verified_search

def execute(problem,seed=None):
    kind=problem.output.kind
    if kind in {OutputKind.ONE,OutputKind.EXISTS}:
        i=next((i for i in range(problem.size) if problem.evaluate(i)),None)
        return i if kind==OutputKind.ONE else i is not None
    if kind not in {OutputKind.SAMPLE,OutputKind.TOP_K,OutputKind.COUNT,OutputKind.ENUMERATE_ALL}: raise NotImplementedError(kind)
    ids=problem.matching_indices()
    if kind==OutputKind.COUNT: return len(ids)
    if kind==OutputKind.SAMPLE: return Random(seed).sample(ids,min(len(ids),problem.output.limit))
    if kind==OutputKind.TOP_K:
        if problem.score is None: raise ValueError('score required')
        return sorted(ids,key=lambda i:(-problem.score(problem.accessor(i)),i))[:problem.output.limit]
    return ids

def enumerate_simulated(n,predicate,confidence=.95,seed=None):
    rng=Random(seed); found=set(); phases=calls=0
    for _ in range(n+1):
        run=verified_search(n,lambda i:i not in found and predicate(i),1-(1-confidence)/(n+1),seed=rng.randrange(2**63))
        phases+=run.phase_calls; calls+=run.simulator_predicate_calls
        if run.witness is None: break
        found.add(run.witness)
    return sorted(found),phases,calls
