from dataclasses import dataclass
from math import ceil, isfinite
from locusq.core.contracts import AccessModel, OutputContract, OutputKind
from locusq.core.resources import ResourceEstimate, address_qubits
from locusq.kernels.reliable import budget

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
    coherent_access: bool = False
    access_assumption: str = ''
    def __post_init__(self):
        for k,v in vars(self).items():
            if k.endswith('cost') or k == 'output_cost_per_item':
                if not isfinite(v) or v < 0: raise ValueError('invalid cost')

@dataclass(frozen=True)
class ExecutionPlan:
    strategy: str
    estimated_cost: float
    resources: ResourceEstimate
    reason: str
    failure_bound: float = 0.0
    attempts: int = 0

class Planner:
    def candidates(self,size:int,estimated_matches:float,output:OutputContract,costs:CostModel,access_model:AccessModel=AccessModel.CLASSICAL_MEMORY,*,exact_matches:int|None=None):
        if size<0 or not 0<=estimated_matches<=size: raise ValueError('invalid population')
        if exact_matches is not None and (not isinstance(exact_matches,int) or not 0<=exact_matches<=size): raise ValueError('invalid exact count')
        if output.kind in {OutputKind.AGGREGATE,OutputKind.COMPACT_DESCRIPTION,OutputKind.QUANTUM_STATE}: raise NotImplementedError('output requires specialized contract')
        m = exact_matches if exact_matches is not None else size
        outputs = m if output.kind==OutputKind.ENUMERATE_ALL else min(output.limit,m) if output.kind in {OutputKind.TOP_K,OutputKind.SAMPLE} else 1
        out = outputs*costs.output_cost_per_item
        unit = costs.access_cost+costs.predicate_cost
        ranking = size*ceil(__import__('math').log2(max(size,1))) * costs.predicate_cost if output.kind==OutputKind.TOP_K else 0
        plans=[ExecutionPlan('classical_scan',size*unit+out+ranking,ResourceEstimate(0,size,output_cost=out),'Complete scan; top-k includes comparison-sort proxy.')]
        if not costs.quantum_available or not costs.coherent_access: return plans
        if output.kind not in {OutputKind.ONE,OutputKind.EXISTS,OutputKind.SAMPLE} or (output.kind==OutputKind.SAMPLE and output.limit!=1): return plans
        b=budget(size,exact_matches,output.confidence)
        setup=costs.setup_cost+(size*costs.access_cost if access_model==AccessModel.CLASSICAL_MEMORY else 0)
        q=b.phase_calls
        total=setup+costs.transfer_cost+q*(unit+costs.uncompute_cost+costs.diffusion_cost)+b.attempts*unit+out
        plans.append(ExecutionPlan('amplitude_amplification',total,ResourceEstimate(q,b.attempts,address_qubits(size)+1,setup_cost=setup,transfer_cost=costs.transfer_cost,output_cost=out),'Conditional ideal coherent access: '+(costs.access_assumption or 'caller asserts lookup, inverse and preparation costs; not compiled'),b.failure_bound,b.attempts))
        return plans
    def choose(self,*args,**kwargs):
        return min(self.candidates(*args,**kwargs),key=lambda p:p.estimated_cost)
