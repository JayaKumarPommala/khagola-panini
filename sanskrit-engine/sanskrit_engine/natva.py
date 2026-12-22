"""Bounded same-pada ṇatva for 8.4.1–2 with the 8.4.37 exclusion.

The caller establishes a single pada and any num positions. This module
does not infer word boundaries, augments, or other ṇatva provisions.
"""
from dataclasses import dataclass
from .phonology import ALL, VOWELS


@dataclass(frozen=True)
class NatvaStep:
    rule: str
    slot: int
    trigger: int
    before: tuple[str, ...]
    after: tuple[str, ...]
    blocked: bool = False


AT = frozenset(VOWELS) | frozenset(("h", "y", "v", "r"))
KU = frozenset(("k", "kh", "g", "gh", "ṅ"))
PU = frozenset(("p", "ph", "b", "bh", "m"))
TRANSPARENT = AT | KU | PU
TRIGGERS = frozenset(("r", "ṣ"))


def apply_natva(tokens, *, same_pada: bool, num_positions=()):
    """Return tokens and decisions for explicitly established same-pada input.

    num_positions identifies surface n or ṃ originating in a num augment.
    Final n is blocked by 8.4.37. Rule-specific exceptions beyond this
    restricted domain must be handled by the caller.
    """
    tokens = tuple(tokens)
    if not isinstance(same_pada, bool) or any(t not in ALL for t in tokens):
        raise ValueError("supported phonemes and explicit same_pada required")
    nums = frozenset(num_positions)
    if any(not isinstance(i, int) or not 0 <= i < len(tokens)
           or tokens[i] not in ("n", "ṃ") for i in nums):
        raise ValueError("num positions must identify n or ṃ")
    if not same_pada:
        return tokens, ()
    current = list(tokens)
    steps = []
    for i, sound in enumerate(tokens):
        if sound != "n" or i in nums:
            continue
        j = i - 1
        while j >= 0:
            if current[j] in TRIGGERS:
                break
            if current[j] not in TRANSPARENT and j not in nums:
                break
            j -= 1
        if j < 0 or current[j] not in TRIGGERS:
            continue
        before = tuple(current)
        if i == len(current) - 1:
            steps.append(NatvaStep("8.4.37", i, j, before, before, True))
        else:
            current[i] = "ṇ"
            rule = "8.4.1" if j == i - 1 else "8.4.2"
            steps.append(NatvaStep(rule, i, j, before, tuple(current)))
    return tuple(current), tuple(steps)
