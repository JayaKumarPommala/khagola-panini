"""Compile previously recorded native adhikāra declarations into plan guards.

Owners are explicitly selected; unselected traditions/ranges are not inferred.
Reader eligibility is computed from the existing endpoints and membership lists,
never numerical proximity for list-based declarations.
"""
from dataclasses import dataclass
from functools import lru_cache
from .scope_bindings_028 import ranges,inherited as range_inherited
from .scope_bindings_029 import scopes,inherited as member_inherited
from .rule_scope import ScopeError

def owners():
    return frozenset([r.rule_id for r in ranges()]+[r.rule_id for r in scopes()])

@lru_cache(maxsize=8192)
def _all_bindings(reader):
    return tuple(dict.fromkeys(range_inherited(reader)+member_inherited(reader)))

@dataclass(frozen=True)
class NativeScopePlan:
    selected: frozenset[str]
    def __post_init__(self):
        if not isinstance(self.selected,frozenset) or not self.selected<=owners():
            raise ScopeError('unknown native scope owner')
    def bindings(self,reader):
        return tuple(b for b in _all_bindings(reader) if b.source in self.selected)
    def matches(self,reader,supplied):
        bindings=self.bindings(reader)
        expected={}
        for b in bindings:
            if b.name in expected and expected[b.name]!=b.value:
                raise ScopeError('ambiguous native scope '+reader+': '+b.name)
            expected[b.name]=b.value
        return all(supplied.get(name)==value for name,value in expected.items())
