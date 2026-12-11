import numpy as np
import pytest
from locusq.kernels.reliable import budget,statevector,verified_search
from locusq.kernels.quantum import grover_success_probability
from locusq.core.reversible import Register,Lookup,Threshold,Oracle
from locusq.core.compressed import DictionaryEncoding
from locusq.core.localization import LocalizationIndex,RegionEstimate
from locusq.core.planner import Planner,CostModel
from locusq.core.contracts import OutputContract,OutputKind,SearchProblem
from locusq.kernels.outputs import execute,enumerate_simulated
from locusq.kernels.surrogate import hybrid_surrogate_search
from locusq.apps.vision.batched import grouped
from locusq.core.workload import RuntimeModel,compare

@pytest.mark.parametrize('n',range(1,18))
def test_amplification(n):
    for m in range(n+1):
        b=budget(n,m,.999)
        a,c=statevector(n,lambda i:i<m,b.iterations)
        assert np.isclose(sum(abs(a[:m])**2),grover_success_probability(n,m,b.iterations))
        assert c==n*b.iterations
        assert b.failure_bound<=.001
        if m:
            L=budget(n,None,.95).iterations+1
            p=.5*m/n+.5*sum(grover_success_probability(n,m,j) for j in range(L))/L
            assert p>=.125-1e-12

def test_planner_regression():
    plans=Planner().candidates(100,25,OutputContract(OutputKind.ONE),CostModel(coherent_access=True),exact_matches=25)
    assert plans[1].resources.oracle_calls==1
    assert plans[1].attempts==1
    assert len(Planner().candidates(100,25,OutputContract(OutputKind.ONE),CostModel()))==1
    assert len(Planner().candidates(100,25,OutputContract(OutputKind.TOP_K),CostModel(coherent_access=True)))==1

@pytest.mark.parametrize('m',[0,10])
def test_localization_extreme(m):
    idx=LocalizationIndex(); idx.upsert(RegionEstimate('x',0,1000)); r=idx.observe('x',m,10)
    assert r.upper_matches>0 and r.lower_matches<1000

def test_reversible():
    reg=Register(3,True); lookup=Lookup((-4,3,0),reg); oracle=Oracle(lookup,Threshold(0))
    for i in range(4):
        for target in range(8): assert lookup.inverse(i,lookup.apply(i,target))==target
        for flag in (0,1):
            a=oracle.apply(i,0,flag); assert a[1]==0; assert oracle.inverse(*a)==(i,0,flag)
            assert oracle.apply(i,0,flag,False)==(i,0,flag)
        assert oracle.evaluate(i)==(i in (1,2))
    with pytest.raises(OverflowError): reg.encode(4)

def test_compressed():
    vals=[-1,2,-1,2]*8; enc=DictionaryEncoding.encode(vals,Register(4,True))
    for i,v in enumerate(vals):
        for t in range(16):
            a,w=enc.apply(i,t); assert w==0; assert enc.apply(i,a)==(t,0); assert a==t^(v%16)
    assert enc.storage_bits<4*len(vals)

def test_outputs():
    p=SearchProblem.from_sequence([2,2,1,9],lambda v:v<9,score=float,output=OutputContract(OutputKind.TOP_K,limit=2)); assert execute(p)==[0,1]
    assert enumerate_simulated(7,lambda i:i in (1,6),.999,42)[0]==[1,6]
    assert verified_search(7,lambda i:False,seed=1).witness is None
    assert verified_search(7,lambda i:True,exact_matches=7,seed=1).phase_calls==0

def test_surrogate_fallback():
    r=hybrid_surrogate_search([0,1,2],lambda x:x==0,lambda x:x>0,limit=3,fallback=True)
    assert r.indices==[1,2] and r.complete and r.modeled_quantum_queries is None

def test_batch_workload():
    assert grouped([0,1,2],[(0,1),(1,3),(3,4)],lambda x:x,score=float)==[0,2,None]
    assert compare(RuntimeModel(0,2),RuntimeModel(10,1),20)['winner']=='quantum'

def test_gate_compilation():
    from locusq.backends.reference_circuit import compile_lookup,compile_threshold,apply_gates
    lookup=Lookup((-2,1,3),Register(3,True)); a,gates=compile_lookup(lookup)
    for i in range(4):
        for t in range(8):
            x=i|(t<<a); y=apply_gates(x,gates)
            assert y==i|(lookup.apply(i,t)<<a)
            assert apply_gates(y,gates[::-1])==x
    width,gates=compile_threshold(lookup,0)
    for i in range(4):
        for flag in (0,1):
            x=i|(flag<<(width-1)); y=apply_gates(x,gates)
            assert y==i|((flag^(i in (1,2)))<<(width-1))
            assert apply_gates(y,gates[::-1])==x
