"""Matched witness workloads; simulation and estimates are separate."""
import argparse
import json
from random import Random
from time import perf_counter
from locusq.kernels.reliable import budget, verified_search
from locusq.kernels.classical import linear_find

def run(population, matches, repeats, seed=42):
    if population<1 or not 0<=matches<=population or repeats<1: raise ValueError('invalid benchmark')
    rng=Random(seed); values=[True]*matches+[False]*(population-matches); rng.shuffle(values)
    elapsed=0.; calls=0; sim=0.; sim_calls=0; successes=0
    for _ in range(repeats):
        start=perf_counter(); i=linear_find(values,bool); elapsed+=perf_counter()-start
        calls+=population if i is None else i+1
        if population<=1024:
            start=perf_counter(); r=verified_search(population,values.__getitem__,seed=rng.randrange(2**63)); sim+=perf_counter()-start
            sim_calls+=r.simulator_predicate_calls; successes+=((r.witness is not None)==(matches>0))
    b=budget(population,None,.95)
    return dict(population=population,matches=matches,repeats=repeats,seed=seed,output='one',confidence=.95,classical_seconds=elapsed,classical_predicate_calls=calls,simulation_seconds=sim if population<=1024 else None,simulation_predicate_calls=sim_calls if population<=1024 else None,simulation_correct=successes if population<=1024 else None,phase_calls_upper_per_query=b.phase_calls,verification_upper_per_query=b.attempts,physical_seconds=None)

def main():
    p=argparse.ArgumentParser(); p.add_argument('--population',type=int,default=128); p.add_argument('--matches',type=int,default=4); p.add_argument('--repeats',type=int,default=5); a=p.parse_args(); print(json.dumps(run(a.population,a.matches,a.repeats),indent=2))
if __name__=='__main__': main()
