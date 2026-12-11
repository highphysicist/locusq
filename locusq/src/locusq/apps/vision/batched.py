"""Disjoint half-open interval reference queries; not a quantum speedup claim."""
from random import Random

def grouped(values,intervals,key,predicate=lambda x:True,score=None,seed=None):
    intervals=list(intervals)
    if any(a>=b for a,b in intervals) or any(b>c for (_,b),(c,_) in zip(intervals,intervals[1:])): raise ValueError('intervals must be sorted and disjoint')
    rng=Random(seed); result=[]
    for a,b in intervals:
        ids=[i for i,v in enumerate(values) if a<=key(v)<b and predicate(v)]
        result.append(None if not ids else rng.choice(ids) if score is None else min(ids,key=lambda i:(-score(values[i]),i)))
    return result
