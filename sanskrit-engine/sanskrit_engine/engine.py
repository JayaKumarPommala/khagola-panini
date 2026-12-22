"""Explicit, conservative rewrite infrastructure for bounded rule domains.

This is an execution substrate. Sanskrit-specific visibility and precedence
must be supplied as separately justified policies.
"""
from dataclasses import dataclass
from typing import Callable, Iterable, Mapping

@dataclass(frozen=True)
class Proposal:
    rule: str
    start: int
    stop: int  # exclusive
    replacement: tuple[str, ...]
    optional: bool = False

class RuleConflict(ValueError):
    pass

class UnresolvedOption(ValueError):
    pass

class RewriteLimit(RuntimeError):
    pass

class Policy:
    def __init__(self, overrides: Iterable[tuple[str, str]] = ()):
        edges = set(overrides)
        while True:
            expanded = edges | {(a,d) for a,b in edges for c,d in edges if b == c}
            if expanded == edges:
                break
            edges = expanded
        if any(a == b for a,b in edges):
            raise RuleConflict("cyclic override policy")
        self.overrides = frozenset(edges)

    def resolve(self, proposals: Iterable[Proposal], size: int, *,
                options: Mapping[str, bool] | None = None,
                visible: Callable[[Proposal], bool] | None = None) -> Proposal | None:
        options = {} if options is None else options
        candidates = []
        for p in proposals:
            if not (0 <= p.start < p.stop <= size):
                raise ValueError("invalid proposal span")
            if visible is not None and not visible(p):
                continue
            if p.optional:
                if p.rule not in options:
                    raise UnresolvedOption(p.rule)
                if not options[p.rule]:
                    continue
            if p not in candidates:
                candidates.append(p)
        if not candidates:
            return None
        first = min(p.start for p in candidates)
        at_left = [p for p in candidates if p.start == first]
        # A winner must defeat every proposal overlapping its own span.
        winners = []
        for p in at_left:
            rivals = [q for q in candidates if q != p and
                      p.start < q.stop and q.start < p.stop]
            if all((p.rule, q.rule) in self.overrides for q in rivals):
                winners.append(p)
        if len(winners) != 1:
            raise RuleConflict("unresolved overlapping proposals: " +
                               ", ".join(sorted({p.rule for p in candidates
                                                 if p.start == first})))
        return winners[0]

@dataclass(frozen=True)
class Applied:
    proposal: Proposal
    before: tuple[str, ...]
    after: tuple[str, ...]

def apply(tokens: tuple[str, ...], p: Proposal) -> Applied:
    if not (0 <= p.start < p.stop <= len(tokens)):
        raise ValueError("invalid proposal span")
    after = tokens[:p.start] + p.replacement + tokens[p.stop:]
    if after == tokens:
        raise ValueError("rewrite makes no change")
    return Applied(p, tokens, after)

def derive(tokens: tuple[str, ...],
           propose: Callable[[tuple[str, ...]], Iterable[Proposal]],
           policy: Policy, *, max_steps: int = 100,
           options: Mapping[str, bool] | None = None,
           visible: Callable[[Proposal], bool] | None = None
           ) -> tuple[tuple[str, ...], tuple[Applied, ...]]:
    """Run a caller-supplied bounded rewrite system until no proposal remains."""
    if max_steps < 0:
        raise ValueError("negative step limit")
    trace = []
    seen = {tokens}
    while True:
        p = policy.resolve(propose(tokens), len(tokens), options=options, visible=visible)
        if p is None:
            return tokens, tuple(trace)
        if len(trace) >= max_steps:
            raise RewriteLimit("step limit reached")
        event = apply(tokens, p)
        if event.after in seen:
            raise RewriteLimit("repeated state")
        trace.append(event)
        tokens = event.after
        seen.add(tokens)
