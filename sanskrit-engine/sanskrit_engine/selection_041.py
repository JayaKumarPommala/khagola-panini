"""Catalogue-wide candidate discovery. Missing context is never a negative match."""
from dataclasses import dataclass
from .derivation_coordinator import registry,inspect_rule,State
from .native_scope_plan import owners, NativeScopePlan
from .instruction_plan_039 import RULES
from .tripadi import rule_key
from .history_040 import Reader

@dataclass(frozen=True)
class Candidate:
    rule: str
    events: tuple

@dataclass(frozen=True)
class Discovery:
    candidates: tuple[Candidate,...]
    nonmatches: tuple[str,...]
    unassessed: tuple[tuple[str,str],...]
    rejected: tuple[tuple[str,str],...]
    @property
    def exhaustive(self):return not self.unassessed and not self.rejected

def discover(state,provider,*,history=None,scope_plan=None,scope_facts=None):
    """Visit every registered ID; provider returns typed context or None.

    Scope/instruction owners are reported separately rather than invoked
    as surface rules. No numeric tie-break or first-match selection.
    """
    if not isinstance(state,State):raise TypeError('State required')
    if history is not None and history.surface()!=state:raise ValueError('history/current state mismatch')
    if scope_plan is not None and not isinstance(scope_plan,NativeScopePlan):raise TypeError('NativeScopePlan required')
    found=[];miss=[];unknown=[];bad=[];scope_owners=owners()
    for rid in sorted(registry(),key=rule_key):
        if rid in scope_owners or rid in RULES:
            unknown.append((rid,'scope or reader-bound instruction owner'));continue
        try:
            s=history.view(Reader(rid)).state if history is not None else state
            if scope_plan is not None and scope_plan.bindings(rid):
                if scope_facts is None:
                    unknown.append((rid,'scope facts missing'));continue
                if not scope_plan.matches(rid,scope_facts(s,rid)):
                    miss.append(rid);continue
            c=provider(s,rid)
            if c is None:unknown.append((rid,'context not supplied'));continue
            # Do not count an event generated on a stale state.
            from .specialized_adapters import StageContext
            from .affix_licensing import Context as AffixContext
            from .compound_accent import Compound
            from .context_proposals import Context
            active=s.affix.name if s.affix and not s.affix.elided else ''
            if isinstance(c,StageContext):ok=c.state==s
            elif isinstance(c,AffixContext):ok=(c.stem,c.affix)==(s.stem,active)
            elif isinstance(c,Compound):ok=(c.left.stem,c.right.stem,c.suffix)==(s.stem,s.right_text,active)
            elif isinstance(c,Context):ok=(c.stem,c.right,c.a,c.tones)==(s.stem,s.right_text,active,s.context(evidence=c.evidence).tones)
            else:ok=False
            if not ok:raise ValueError('stale context')
            events=inspect_rule(rid,c)
            if events:found.append(Candidate(rid,events))
            else:miss.append(rid)
        except (ValueError,TypeError,KeyError) as e:bad.append((rid,str(e)))
    return Discovery(tuple(found),tuple(miss),tuple(unknown),tuple(bad))

def select_candidate(discovery, *, grounds=(), allowed_unassessed=False):
    """Conservative selection by explicit precedence, never catalogue order.

    A bounded consumer may opt into selection among assessed candidates;
    catalogue-wide completeness is not inferred from this opt-in.
    """
    from .paribhasha import ScopedPrecedence
    if not isinstance(discovery,Discovery):raise TypeError('Discovery required')
    if discovery.rejected or (discovery.unassessed and not allowed_unassessed):
        raise ValueError('candidate context incomplete')
    active=discovery.candidates
    if not active:return None
    if any(any(e.action=='block' or e.optional for e in x.events) or len(x.events)!=1 for x in active):
        raise ValueError('explicit prohibition or alternative resolution required')
    grounds=tuple(grounds)
    ids={x.rule for x in active}
    if any(not {g.winner,g.loser}<=ids for g in grounds):raise ValueError('precedence ground outside current candidates')
    policy=ScopedPrecedence(grounds).policy
    winners=[x for x in active if all(x.rule==y.rule or (x.rule,y.rule) in policy.overrides for y in active)]
    if len(winners)!=1:raise ValueError('unresolved simultaneous candidates')
    return winners[0]
