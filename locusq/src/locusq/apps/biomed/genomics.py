from __future__ import annotations


_COMPLEMENT = str.maketrans("ACGTNacgtn", "TGCANtgcan")


def reverse_complement(sequence: str) -> str:
    return sequence.translate(_COMPLEMENT)[::-1]


def find_kmers(
    sequence: str, patterns: set[str], include_reverse: bool = False
) -> list[tuple[int, str]]:
    if not patterns:
        return []
    lengths = {len(pattern) for pattern in patterns}
    if len(lengths) != 1 or 0 in lengths:
        raise ValueError("patterns must have one positive k")
    k = lengths.pop()
    normalized = {pattern.upper() for pattern in patterns}
    if include_reverse:
        normalized |= {reverse_complement(pattern).upper() for pattern in patterns}
    text = sequence.upper()
    return [
        (i, text[i : i + k])
        for i in range(max(0, len(text) - k + 1))
        if text[i : i + k] in normalized
    ]

