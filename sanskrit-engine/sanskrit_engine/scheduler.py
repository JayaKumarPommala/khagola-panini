"""Explicit rule scheduling over a caller-provided, source-curated rule set.

Conditions and precedence must be supplied by the grammar author. No rule
is assumed applicable solely because its numerical ID is later.
"""
from dataclasses import dataclass
from .engine import derive, Proposal, Policy
from .tripadi import rule_key
from .rule_scope import ScopeRegistry
from .paribhasha import Ground

@dataclass(frozen=True)
class Operation:
    rule: str
    propose: object
    scope: str | None = None
    optional: bool = False

class Scheduler:
    def __init__(self, operations, *, grounds=(), scopes: ScopeRegistry | None = None):
        self.operations = tuple(operations)
        if len({op.rule for op in self.operations}) != len(self.operations):
            raise ValueError("duplicate rule")
        for op in self.operations:
            rule_key(op.rule)
            if op.scope is not None and scopes is None:
                raise ValueError("scope registry required")
            if op.scope is not None:
                scopes.resolve(op.scope)
        self.scopes = scopes
        self.policy = Policy((g.winner,g.loser) for g in grounds)

    def run(self, tokens, *, context=None, options=None, max_steps=100, visible=None):
        context = {} if context is None else context
        def proposals(state):
            for op in self.operations:
                if op.scope is not None and not self.scopes.matches(op.scope,context):
                    continue
                for start, stop, replacement in op.propose(state,context):
                    yield Proposal(op.rule,start,stop,tuple(replacement),op.optional)
        return derive(tuple(tokens),proposals,self.policy,max_steps=max_steps,
                      options=options,visible=visible)

    def alternatives(self, tokens, *, context=None, options=None, max_branches=64,
                     max_steps=100, visible=None):
        from .engine import alternatives
        context = {} if context is None else context
        def proposals(state):
            for op in self.operations:
                if op.scope is not None and not self.scopes.matches(op.scope,context):
                    continue
                for start, stop, replacement in op.propose(state,context):
                    yield Proposal(op.rule,start,stop,tuple(replacement),op.optional)
        return alternatives(tokens,proposals,self.policy,options=options,
                            max_branches=max_branches,max_steps=max_steps,visible=visible)

    @classmethod
    def from_corpus(cls, db, version, operations):
        from .corpus import load_scopes, load_grounds
        return cls(operations,scopes=load_scopes(db,version),
                   grounds=load_grounds(db,version))
