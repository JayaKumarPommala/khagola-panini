"""Scoped, evidence-bearing precedence for explicitly established conflicts.

1.4.2 is not a blanket last-rule-wins policy. Equal strength and simultaneous
applicability must be established by the caller before registering such a pair.
"""
from dataclasses import dataclass
from .engine import Policy, Proposal
from .tripadi import rule_key


@dataclass(frozen=True)
class Ground:
    winner: str
    loser: str
    basis: str
    source: str
    explanation: str


def equal_strength_pair(a: str, b: str, *, justification: str) -> Ground:
    """Declare a pair already established as equal-strength and incompatible."""
    if not justification.strip() or rule_key(a) == rule_key(b):
        raise ValueError("distinct rules and a justification are required")
    winner, loser = sorted((a, b), key=rule_key, reverse=True)
    return Ground(winner, loser, "1.4.2", "1.4.2",
                  "Equal-strength conflict established by caller: " + justification)


@dataclass(frozen=True)
class Decision:
    winner: str
    defeated: str
    grounds: tuple[Ground, ...]


class ScopedPrecedence:
    def __init__(self, grounds: tuple[Ground, ...] = ()):
        self.grounds = tuple(grounds)
        self.policy = Policy((g.winner, g.loser) for g in self.grounds)

    def _path(self, start: str, end: str) -> tuple[Ground, ...]:
        queue = [(start, ())]
        seen = {start}
        for node, path in queue:
            for g in self.grounds:
                if g.winner != node or g.loser in seen:
                    continue
                next_path = path + (g,)
                if g.loser == end:
                    return next_path
                seen.add(g.loser)
                queue.append((g.loser, next_path))
        raise ValueError("missing precedence justification")

    def resolve(self, proposals, size: int, **context):
        proposals = tuple(proposals)
        visible = context.pop("visible", None)
        if any(not (0 <= p.start < p.stop <= size) for p in proposals):
            raise ValueError("invalid proposal span")
        if visible is not None:
            proposals = tuple(p for p in proposals if visible(p))
        winner = self.policy.resolve(proposals, size, **context)
        if winner is None:
            return None, ()
        options = context.get("options") or {}
        rivals = dict.fromkeys(p for p in proposals if p != winner
            and p.start < winner.stop and winner.start < p.stop
            and (not p.optional or bool(options.get(p.rule))))
        decisions = tuple(Decision(winner.rule, p.rule, self._path(winner.rule, p.rule))
                          for p in rivals)
        return winner, decisions


# In the supported vowel domain, savarṇa coalescence blocks the general
# ik-to-yaṇ substitution. This is a local exception, not an ordering by number.
VOWEL_PRECEDENCE = ScopedPrecedence((
    Ground("6.1.101", "6.1.77", "exception", "6.1.101 / 6.1.77",
           "Homogeneous vowels take the long substitute instead of yaṇ."),
))
