"""Executable basis-permutation reference; no hardware gate-count claims."""
from dataclasses import dataclass

@dataclass(frozen=True)
class Register:
    width: int
    signed: bool = False
    def __post_init__(self):
        if self.width<1: raise ValueError('width must be positive')
    def encode(self,value:int):
        lo=-(1<<(self.width-1)) if self.signed else 0
        hi=(1<<(self.width-int(self.signed)))-1
        if not lo<=value<=hi: raise OverflowError(value)
        return value%(1<<self.width)
    def decode(self,bits:int):
        if not 0<=bits<1<<self.width: raise ValueError('invalid bits')
        return bits-(1<<self.width) if self.signed and bits>>(self.width-1) else bits

@dataclass(frozen=True)
class Lookup:
    words: tuple[int,...]
    register: Register
    def __post_init__(self):
        for v in self.words: self.register.encode(v)
    def apply(self,address,target):
        if address<0 or not 0<=target<1<<self.register.width: raise ValueError('invalid basis')
        return target ^ (self.register.encode(self.words[address]) if address<len(self.words) else 0)
    inverse=apply

@dataclass(frozen=True)
class Threshold:
    value: int
    def evaluate(self,value): return value>=self.value

@dataclass(frozen=True)
class Oracle:
    lookup: Lookup
    predicate: Threshold
    def apply(self,address,workspace,flag,control=True):
        if workspace!=0 or flag not in (0,1): raise ValueError('requires clean workspace and bit flag')
        if not control: return address,workspace,flag
        data=self.lookup.apply(address,workspace)
        marked=address<len(self.lookup.words) and self.predicate.evaluate(self.lookup.register.decode(data))
        return address,self.lookup.inverse(address,data),flag^int(marked)
    inverse=apply
    def evaluate(self,address): return bool(self.apply(address,0,0)[2])
