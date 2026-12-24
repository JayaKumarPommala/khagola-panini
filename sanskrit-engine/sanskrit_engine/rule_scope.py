"""Explicit, auditable inheritance for a bounded set of grammatical contexts.

Inheritance edges are curated per rule. Numeric proximity never implies
anuvṛtti. A binding records its original source even across several edges.
"""
from dataclasses import dataclass
from typing import Iterable


@dataclass(frozen=True)
class Binding:
    name: str
    value: str
    source: str


@dataclass(frozen=True)
class Scope:
    rule: str
    parents: tuple[str, ...] = ()
    local: tuple[Binding, ...] = ()
    omit: tuple[str, ...] = ()


class ScopeError(ValueError):
    pass


class ScopeRegistry:
    def __init__(self, scopes: Iterable[Scope]):
        self._scopes = {}
        for scope in scopes:
            if scope.rule in self._scopes:
                raise ScopeError(f"duplicate scope {scope.rule}")
            if len({b.name for b in scope.local}) != len(scope.local):
                raise ScopeError(f"duplicate local binding in {scope.rule}")
            self._scopes[scope.rule] = scope

    def resolve(self, rule: str) -> tuple[Binding, ...]:
        def visit(key, path):
            if key in path:
                raise ScopeError(f"cyclic inheritance at {key}")
            if key not in self._scopes:
                raise ScopeError(f"unknown scope {key}")
            scope = self._scopes[key]
            inherited = {}
            conflicts = set()
            for parent in scope.parents:
                for b in visit(parent, path | {key}).values():
                    if b.name in inherited and inherited[b.name] != b:
                        conflicts.add(b.name)
                    inherited[b.name] = b
            for name in scope.omit:
                inherited.pop(name, None)
                conflicts.discard(name)
            for b in scope.local:
                inherited[b.name] = b
                conflicts.discard(b.name)
            if conflicts:
                raise ScopeError(f"ambiguous bindings in {key}: {sorted(conflicts)}")
            return inherited
        return tuple(visit(rule, set()).values())

    def matches(self, rule: str, supplied: dict[str, str]) -> bool:
        """Require an explicit matching value for each resolved binding."""
        return all(supplied.get(b.name) == b.value for b in self.resolve(rule))


# Limited source-located context for 6.1.77–78. 6.1.72 supplies
# saṃhitā; 6.1.77 supplies the following-vowel condition to 6.1.78.
# These edges are curated, not an inferred continuous range.
VOWEL_SCOPE = ScopeRegistry((
    Scope("6.1.72", local=(Binding("context", "samhita", "6.1.72"),)),
    Scope("6.1.77", ("6.1.72",),
          (Binding("following", "ac", "6.1.77"),)),
    Scope("6.1.78", ("6.1.77",)),
))
