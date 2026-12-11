from __future__ import annotations

from dataclasses import dataclass


@dataclass(frozen=True)
class BitPackedBooleans:
    payload: bytes
    length: int

    @classmethod
    def encode(cls, values: list[bool]) -> BitPackedBooleans:
        payload = bytearray((len(values) + 7) // 8)
        for i, value in enumerate(values):
            if value:
                payload[i // 8] |= 1 << (i % 8)
        return cls(bytes(payload), len(values))

    def decode(self, index: int) -> bool:
        if not 0 <= index < self.length:
            raise IndexError(index)
        return bool(self.payload[index // 8] & (1 << (index % 8)))

    @property
    def storage_bits(self) -> int:
        return len(self.payload) * 8

