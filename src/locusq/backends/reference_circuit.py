"""Small explicit controlled-X gate lists, executable on computational basis states."""
from dataclasses import dataclass
from locusq.core.reversible import Lookup

@dataclass(frozen=True)
class ControlledX:
    target: int
    controls: tuple[tuple[int,int],...]
    def apply(self,basis:int)->int:
        return basis^(1<<self.target) if all((basis>>i)&1==v for i,v in self.controls) else basis

def compile_lookup(lookup:Lookup)->tuple[int,tuple[ControlledX,...]]:
    a=max(1,(len(lookup.words)-1).bit_length()); gates=[]
    for i,word in enumerate(lookup.words):
        controls=tuple((j,(i>>j)&1) for j in range(a))
        for j in range(lookup.register.width):
            if (lookup.register.encode(word)>>j)&1: gates.append(ControlledX(a+j,controls))
    return a,tuple(gates)

def apply_gates(basis:int,gates:tuple[ControlledX,...])->int:
    for gate in gates: basis=gate.apply(basis)
    return basis

def compile_threshold(lookup:Lookup,threshold:int):
    a,gates=compile_lookup(lookup); w=lookup.register.width; mark=[]
    # Explicit truth table synthesis; exponential in data width, not an efficient comparator.
    if w>12: raise ValueError('reference comparator width exceeds 12')
    for i in range(len(lookup.words)):
        for bits in range(1<<w):
            if lookup.register.decode(bits)>=threshold:
                controls=tuple((j,(i>>j)&1) for j in range(a))+tuple((a+j,(bits>>j)&1) for j in range(w))
                mark.append(ControlledX(a+w,controls))
    return a+w+1,gates+tuple(mark)+gates[::-1]
