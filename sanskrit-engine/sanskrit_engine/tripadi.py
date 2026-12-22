"""Bounded rule-relative visibility for fixed-width Tripādī substitutions.

The base is the completed pre-Tripādī representation. Each slot holds one
phoneme or technical symbol. Length-changing operations and general
asiddhavat rules require a richer representation and are outside this model.
"""
from dataclasses import dataclass
import re


def rule_key(rule: str) -> tuple[int, int, int]:
    if not isinstance(rule, str) or not re.fullmatch(r"[1-8]\.[1-4]\.[1-9][0-9]*", rule):
        raise ValueError(f"invalid rule number {rule!r}")
    return tuple(map(int, rule.split(".")))


def is_tripadi(rule: str) -> bool:
    chapter, quarter, _ = rule_key(rule)
    return chapter == 8 and quarter >= 2


@dataclass(frozen=True)
class Change:
    rule: str
    slot: int
    before: str
    after: str


@dataclass(frozen=True)
class View:
    rule: str
    tokens: tuple[str, ...]
    visible: tuple[Change, ...]
    hidden: tuple[Change, ...]


class TripadiHistory:
    """Project earlier substitutions into the view of a particular rule.

    A rule sees changes from strictly earlier Tripādī rules. Its own writes
    are treated as one pass. Pre-Tripādī readers see only the base. Writes
    to a slot must follow increasing rule order, preventing clobbered history.
    """
    def __init__(self, base: tuple[str, ...]):
        self.base = tuple(base)
        if any(not isinstance(t, str) or not t for t in self.base):
            raise ValueError("nonempty slot symbols required")
        self._changes: list[Change] = []

    def view(self, rule: str) -> View:
        key = rule_key(rule)
        tokens = list(self.base)
        visible, hidden = [], []
        for change in self._changes:
            if is_tripadi(rule) and rule_key(change.rule) < key:
                tokens[change.slot] = change.after
                visible.append(change)
            else:
                hidden.append(change)
        return View(rule, tuple(tokens), tuple(visible), tuple(hidden))

    def substitute(self, rule: str, slot: int, expected: str, replacement: str) -> Change:
        if not is_tripadi(rule):
            raise ValueError("only Tripādī writes are supported")
        if not 0 <= slot < len(self.base):
            raise IndexError(slot)
        if not isinstance(replacement, str) or not replacement or replacement == expected:
            raise ValueError("a distinct nonempty replacement is required")
        if any(c.slot == slot and rule_key(c.rule) >= rule_key(rule) for c in self._changes):
            raise ValueError("slot writes must follow strictly increasing rule order")
        if self.view(rule).tokens[slot] != expected:
            raise ValueError("expected symbol is not visible to this rule")
        change = Change(rule, slot, expected, replacement)
        self._changes.append(change)
        return change

    def surface(self) -> tuple[str, ...]:
        tokens = list(self.base)
        for change in self._changes:
            tokens[change.slot] = change.after
        return tuple(tokens)


def pause_final_s(surface: str) -> tuple[str, str]:
    """Bounded final-s path after caller establishes pada and pause.

    The technical ru marker and its deletion are normalized to r in the
    visibility history. The caller retains those steps in its prakriyā trace.
    """
    if not surface.endswith("s"):
        raise ValueError("expected pada-final s")
    h = TripadiHistory(("s",))
    h.substitute("8.2.66", 0, "s", "r")
    r = surface[:-1] + h.view("8.3.15").tokens[0]
    h.substitute("8.3.15", 0, "r", "ḥ")
    return r, surface[:-1] + h.surface()[0]
