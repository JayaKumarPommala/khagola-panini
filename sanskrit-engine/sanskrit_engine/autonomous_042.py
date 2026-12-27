"""Guard-driven, reader-relative native selection within an explicit domain.

No per-rule context callback, expected surface, or numeric tie-break.
The domain and closed-world qualifications are semantic input. Unknown
facts remain unknown and conflicting candidates stop the transaction.
"""
from dataclasses import dataclass
from .context_proposals import Context, SCALAR_FIELDS, TAG_FIELDS, DERIVED_FIELDS
from .derivation_coordinator import registry, inspect_rule, State
from .history_040 import Reader
from .history_041 import StateHistory, execute_state_reader
from .native_scope_plan import NativeScopePlan
from .tripadi import rule_key
from .selection_041 import Candidate, Discovery, select_candidate

@dataclass(frozen=True)
class Qualification:
    evidence: str
    scalars: tuple[tuple[str,str],...]=()
    tags: frozenset[str]=frozenset()
    left_tags: frozenset[str]=frozenset()
    right_tags: frozenset[str]=frozenset()
    closed_tags: bool=False
    # Explicit declaration that absent scalar facts are known not to apply
    # in this phase; otherwise they remain unknown.
    closed_scalars: bool=False
    scope: NativeScopePlan=NativeScopePlan(frozenset())
    scope_facts: tuple[tuple[str,str],...]=()
    def __post_init__(self):
        if not self.evidence.strip():raise ValueError('qualification evidence required')
        if len(dict(self.scalars))!=len(self.scalars) or not set(dict(self.scalars))<=SCALAR_FIELDS-{'stem','right','a'}:
            raise ValueError('duplicate or state-owned scalar')
        if len(dict(self.scope_facts))!=len(self.scope_facts):raise ValueError('duplicate scope qualification')
        if type(self.closed_tags) is not bool or type(self.closed_scalars) is not bool:raise ValueError('explicit closure required')

@dataclass(frozen=True)
class Phase:
    name: str
    # Aṣṭādhyāyī pāda prefixes, not individual rule IDs.
    domains: tuple[str,...]
    actions: frozenset[str]
    qualification: Qualification
    def __post_init__(self):
        import re
        if not self.name or not self.domains or any(not re.fullmatch(r'[1-8]\.[1-4]\.',p) for p in self.domains) or not self.actions:
            raise ValueError('phase requires pāda domains and operation classes')

def context(s,q):
    return s.context(evidence=q.evidence,tag=q.tags,ltag=q.left_tags,rtag=q.right_tags,**dict(q.scalars))

def known_guard(row,s,q):
    """Determine whether every guard atom is evaluable from owned/closed facts."""
    for clause in row.guard.split(';'):
        key=clause.split('=',1)[0].rstrip('!')
        if key in TAG_FIELDS:
            if not q.closed_tags:
                # Positive matches are known even in an open tag set; a
                # missing positive or any negative may depend on unknown facts.
                target=set(clause.split('=',1)[1].split(','))
                tags={'tag':q.tags|s.facts,'ltag':q.left_tags,'rtag':q.right_tags}[key]
                if '!=' in clause or not tags&target:return False
        elif key in SCALAR_FIELDS:
            if key not in {'stem','a','right'} and key not in dict(q.scalars) and not q.closed_scalars:return False
        elif key.startswith('root_'):
            if not dict(q.scalars).get('root'):return False
        elif key=='leftend':
            if 'left' not in dict(q.scalars) and not q.closed_scalars:return False
        elif key not in DERIVED_FIELDS and key!='phoneme_count':return False
    return True

def discover_phase(history,phase,*,consumed=frozenset()):
    q=phase.qualification;found=[];miss=[];unknown=[];rejected=[]
    for rid,defs in sorted(registry().items(),key=lambda row:rule_key(row[0])):
        if rid in consumed or not rid.startswith(phase.domains):continue
        # The row-based Context family only. Other families require their
        # own typed input; never invent a negative match for them.
        if not defs[0].module.split('.')[-1].startswith(('context_proposals','native_03')):
            unknown.append((rid,'different context family'));continue
        # Guard ownership is independent of the requested operation. Inspect
        # plausible row definitions only; blockers are never thrown away.
        try:
            view=history.view(Reader(rid));s=view.state
            if not all(known_guard(d.rule,s,q) for d in defs):
                unknown.append((rid,'guard facts missing'));continue
            c=context(s,q)
            ev=inspect_rule(rid,c)
            if not ev:miss.append(rid);continue
            if not any(x.action in phase.actions or x.action=='block' for x in ev):continue
            if q.scope.bindings(rid):
                if not q.scope.matches(rid,dict(q.scope_facts)):
                    unknown.append((rid,'scope not established'));continue
            found.append(Candidate(rid,ev))
        except (ValueError,TypeError,KeyError) as exc:rejected.append((rid,str(exc)))
    return Discovery(tuple(found),tuple(miss),tuple(unknown),tuple(rejected))

@dataclass(frozen=True)
class SessionResult:
    status: str
    state: State
    receipts: tuple
    discoveries: tuple
    reason: str=''

class AutonomousSession:
    """One persistent StateHistory across all qualified native stages.

    Each phase consumes a rule once. Unresolved conflicts, alternatives and
    hidden dependencies are surfaced; no arbitrary branch is selected.
    """
    def __init__(self,initial):
        self.history=StateHistory(initial)
        self.receipts=[];self.discoveries=[]
    def run(self,phases,*,grounds=(),qualified_only=False,max_steps=256):
        if type(max_steps) is not int or max_steps<=0:raise ValueError('positive step budget')
        try:
            for phase in phases:
                consumed=set()
                while True:
                    d=discover_phase(self.history,phase,consumed=frozenset(consumed))
                    self.discoveries.append(d)
                    active={c.rule for c in d.candidates}
                    scoped=tuple(g for g in grounds if {g.winner,g.loser}<=active)
                    c=select_candidate(d,grounds=scoped,allowed_unassessed=qualified_only)
                    if c is None:break
                    if len(self.receipts)>=max_steps:raise ValueError('step budget exhausted')
                    # Do not implicitly materialize or edit on a different
                    # reader view from the one used to select.
                    receipt=execute_state_reader(self.history,Reader(c.rule),lambda state,rid:context(state,phase.qualification))
                    self.receipts.append(receipt)
                    if receipt.events!=c.events:raise ValueError('candidate changed between discovery and application')
                    consumed.add(c.rule)
                    consumed.update(active-{c.rule})
            return SessionResult('qualified_complete' if qualified_only else 'complete',self.history.surface(),tuple(self.receipts),tuple(self.discoveries))
        except (ValueError,TypeError,KeyError) as exc:
            return SessionResult('pending',self.history.surface(),tuple(self.receipts),tuple(self.discoveries),str(exc))

def realize_pending_affix(session,*,evidence):
    """Discover marker readers from the actual pending teaching affix.

    Uses the same StateHistory as the tense/ending selections; no reset or
    fabricated whole-word result. Unknown instruction forms remain pending.
    """
    from .affixes import instruction
    from .phonology import parse,render
    from .it_rules import identify
    from .derivation_coordinator import specialized_context
    s=session.history.surface()
    if not s.affix or s.affix.sounds is not None or s.affix.elided:raise ValueError('pending affix required')
    form=instruction(render(parse(s.affix.name,'devanagari')))
    for rid in sorted({d.rule for d in identify(form).decisions},key=rule_key):
        receipt=execute_state_reader(session.history,Reader(rid),lambda state,rid:specialized_context(state,evidence=evidence,form=form,owner='affix'))
        session.receipts.append(receipt)
    receipt=execute_state_reader(session.history,Reader('1.3.9'),lambda state,rid:specialized_context(state,evidence=evidence))
    session.receipts.append(receipt)
    return session.history.surface()
