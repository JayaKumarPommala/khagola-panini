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
    stop: int  # exclusive; start == stop denotes insertion
    replacement: tuple[str, ...]
    optional: bool = False

def overlaps(a: Proposal, b: Proposal) -> bool:
    """Insertion conflicts at either edge of a replaced span.

    This conservative convention requires an explicit ordering whenever an
    insertion could be attached to either neighboring rewrite.
    """
    if a.start == a.stop:
        return b.start <= a.start <= b.stop
    if b.start == b.stop:
        return a.start <= b.start <= a.stop
    return a.start < b.stop and b.start < a.stop


def valid_span(p: Proposal, size: int) -> bool:
    return 0 <= p.start <= p.stop <= size and (p.start != p.stop or bool(p.replacement))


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
            if not valid_span(p, size):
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
                      overlaps(p, q)]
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
    if not valid_span(p, len(tokens)):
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

@dataclass(frozen=True)
class Alternative:
    output: tuple[str, ...]
    trace: tuple[Applied, ...]
    choices: tuple[tuple[str, bool], ...]

def alternatives(tokens, propose, policy, *, options=None, max_branches=64,
                 max_steps=100, visible=None):
    """Enumerate unresolved optional rules without discarding distinct paths.

    An option is selected once per rule for the whole derivation. For
    occurrence-specific choices, callers must assign distinct rule keys.
    Non-optional conflicts and rewrite limits remain explicit errors.
    """
    if max_branches < 1:
        raise ValueError("positive branch limit required")
    tokens = tuple(tokens)
    pending = [dict(options or {})]
    results = []
    while pending:
        choices = pending.pop()
        try:
            out, trace = derive(tuple(tokens), propose, policy, max_steps=max_steps,
                                options=choices, visible=visible)
        except UnresolvedOption as exc:
            key = exc.args[0]
            if len(results) + len(pending) + 2 > max_branches:
                raise RewriteLimit("alternative branch limit reached") from exc
            pending.extend((dict(choices, **{key:False}),dict(choices, **{key:True})))
            continue
        results.append(Alternative(out,trace,tuple(sorted(choices.items()))))
    return tuple(results)
