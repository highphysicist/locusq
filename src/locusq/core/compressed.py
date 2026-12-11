"""Dictionary lookup reference, with explicit two-stage XOR cleanup."""
from dataclasses import dataclass
from locusq.core.reversible import Lookup, Register

@dataclass(frozen=True)
class DictionaryEncoding:
    dictionary: Lookup
    codes: Lookup
    @classmethod
    def encode(cls,values,register):
        words=tuple(dict.fromkeys(values)); index={v:i for i,v in enumerate(words)}
        return cls(Lookup(words,register),Lookup(tuple(index[v] for v in values),Register(max(1,(len(words)-1).bit_length()))))
    def apply(self,address,target,workspace=0):
        if workspace!=0: raise ValueError('clean code workspace required')
        if not 0<=address<len(self.codes.words): raise IndexError(address)
        code=self.codes.apply(address,workspace)
        return self.dictionary.apply(code,target),self.codes.inverse(address,code)
    @property
    def storage_bits(self):
        return len(self.codes.words)*self.codes.register.width+len(self.dictionary.words)*self.dictionary.register.width
