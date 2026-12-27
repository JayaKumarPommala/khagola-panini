"""Conservative orchestration of the existing explicit-context native rules.

No reference backend is consulted. A plan supplies stage scopes and evidence;
unresolved branches, constraints, and unsupported operands stop atomically.
The default Tripadi pass sees earlier Tripadi writes, not later ones.
"""
from dataclasses import dataclass, replace
from functools import lru_cache
from collections import Counter
from types import MappingProxyType
from . import (context_proposals as c27, context_proposals_028 as c28,
               context_proposals_029 as c29, context_proposals_030 as c30,
               native_031 as n31, native_032 as n32, native_033 as n33,
               native_034 as n34, affix_licensing as al, compound_accent as ca)
from .context_proposals import Context, Event, matches as old_matches
from .native_031 import matches as new_matches
from .phonology import ALL, VOWELS, parse, render
from .it_rules import Upadesa, delete_markers
from .augments import attach
from .paribhasha import Ground, ScopedPrecedence
from .tripadi import rule_key, is_tripadi
from .visibility import EditHistory
from . import specialized_adapters as sa
from . import semantic_stages as sem
from .native_scope_plan import NativeScopePlan, owners as native_scope_owners
from .rule_scope import ScopeError
from . import instruction_plan_039 as ip
from .instruction_plan_039 import InstructionPlan, RULES as INSTRUCTION_RULES
from .specialized_adapters import invoke as invoke_specialized, stage_context as specialized_context

class IntegrationError(ValueError): pass
class UnresolvedDerivation(IntegrationError): pass

@dataclass(frozen=True)
class Definition:
    module: str
    rule: object
    matcher: object
    executor: object

@lru_cache(maxsize=1)
def registry():
    """Row-based and specialized dispatch definitions."""
    index={}
    for mod in (c27,c28,c29,c30,n31,n32,n33,n34,al,ca):
        new=mod in (n31,n32,n33,n34)
        matcher=mod.matches if mod in (al,ca) else new_matches if new else old_matches
        executor=mod._apply_action if mod is ca else mod.execute if new else mod._execute
        rows=mod.rules()+ (mod.variants() if hasattr(mod,'variants') else ())
        for row in rows:
            if row.id in index and index[row.id][0].module!=mod.__name__:
                raise IntegrationError('overlapping rule families: '+row.id)
            index.setdefault(row.id,[]).append(Definition(mod.__name__,row,matcher,executor))
    for rid,adapter in sa.adapters().items():
        if rid in index:raise IntegrationError("overlapping specialized rule: "+rid)
        index[rid]=[Definition(ip.__name__,adapter,None,ip.evaluate) if rid in INSTRUCTION_RULES else Definition(sa.__name__,adapter,None,sa.project)]
    return MappingProxyType({k:tuple(v) for k,v in index.items()})

def inspect_rule(rule, context):
    if rule not in registry():raise IntegrationError('no row-proposal adapter: '+rule)
    module=registry()[rule][0].module
    if module==ip.__name__:raise IntegrationError('reader-bound metarule; use InstructionPlan')
    if module==sa.__name__:
        if not isinstance(context,sa.StageContext):raise TypeError('specialized StageContext required; use specialized_adapters.invoke for query')
        return sa.project(rule,context)
    expected=al.Context if module==al.__name__ else ca.Compound if module==ca.__name__ else Context
    if not isinstance(context,expected):raise TypeError(expected.__name__+' context required')
    out=[]
    for definition in registry()[rule]:
        if definition.matcher(definition.rule,context):
            events=definition.executor(definition.rule,context)
            if module==al.__name__:events=tuple(_affix_event(x,context) for x in events)
            if module==ca.__name__:events=tuple(_accent_event(x,context) for x in events)
            # Legacy JUNC records encode the joined surface as rewrite_segments;
            # their target is explicit in the original operation, not guessed.
            if definition.rule.action.startswith('JUNC:') and ',' not in definition.rule.action:
                events=tuple(replace(e,action='boundary_rewrite',members=(context.stem,context.right))
                             if e.action=='rewrite_segments' else e for e in events)
            if definition.rule.action=='Z:preserve_boundary':
                events=tuple(replace(e,action='retain_junction') for e in events)
            out.extend(events)
    return tuple(dict.fromkeys(out))

def _affix_event(p,c):
    names={'select':'select','substitute_affix':'replace_affix','elide':'elide_affix',
           'fixed':'fixed_form','substitute_stem':'substitute_stem','replace_final':'rewrite_segments',
           'select_and_delete_penultimate':'select_and_substitute','select_and_substitute':'select_and_substitute',
           'block':'block','defer':'retain','elide_and_select':'elide_and_select',
           'augment':'augment_owned_instruction','select_and_augment':'select_and_augment_instruction'}
    kind=names[p.action]
    value=p.augment if p.augment else p.elision if p.elision else p.affix
    return Event(p.rule,kind,value,p.stem,affix=p.affix,optional=p.optional,evidence=p.evidence,
                 target=c.affix if p.action in {'substitute_affix','elide','elide_and_select'} else c.next_affix if p.augment else '')

def _accent_event(p,c):
    if p.blocks:
        return Event(p.rule,'block',','.join(p.blocks),c.left.stem,members=(c.left.stem,c.right.stem),evidence=p.evidence)
    if p.accents is None:
        return Event(p.rule,'retain','compound_accent_alternative',c.left.stem,optional=p.optional,evidence=p.evidence)
    n=len(c.left.vowels)
    names={'udātta':'udatta','svarita':'svarita','independent-svarita':'independent_svarita'}
    tones=tuple((i+(n if side=='R' else 0),names[t]) for side,i,t in p.accents)
    return Event(p.rule,'compound_accent','member_vowel_coordinates',c.left.stem,members=(c.left.stem,c.right.stem),
                 tones=tones,optional=p.optional,evidence=p.evidence)

@dataclass(frozen=True)
class AffixSlot:
    name: str
    sounds: tuple[str,...] | None = None
    elided: bool = False
    deleted: tuple[str,tuple[str,...]]|None=None
    def __post_init__(self):
        if not self.name:raise IntegrationError('affix identity required')
        if self.sounds is not None and any(x not in ALL for x in self.sounds):
            raise IntegrationError('unknown affix phoneme')
        if self.elided and self.sounds!=():raise IntegrationError('elided affix must have empty realization')
        if self.deleted is not None and (not self.elided or self.deleted[0] not in ('ordinary','luk','ślu','lup') or not self.deleted[1] or not set(self.deleted[1])<=ALL):raise IntegrationError('invalid deleted affix provenance')

@dataclass(frozen=True)
class State:
    base: tuple[str,...]
    right: tuple[str,...]=()
    affix: AffixSlot | None=None
    facts: frozenset[str]=frozenset()
    tones: tuple[tuple[int,str],...]=()
    moras: tuple[tuple[int,int],...]=()
    right_tones: tuple[tuple[int,str],...]=()
    syntax: sem.Syntax=sem.Syntax()
    spans: tuple[tuple[str,int,int,str],...]=()
    pada_designated: bool=False
    phoneme_relations: tuple[tuple[str,int,int,str],...]=()
    instruction_decisions: tuple[tuple[str,str,int,bool],...]=()
    def __post_init__(self):
        if not self.base or not set(self.base+self.right)<=ALL:
            raise IntegrationError('base and right must contain ordinary phonemes')
        if not isinstance(self.spans,tuple) or any(not 0<=a<b<=len(self.base) for _,a,b,_ in self.spans):raise IntegrationError('invalid base spans')
        if not isinstance(self.syntax,sem.Syntax):raise IntegrationError('typed syntax required')
        if not isinstance(self.facts,frozenset):raise IntegrationError('immutable facts required')
        nv=sum(x in VOWELS for x in self.base)
        for data,size in ((self.tones,nv),(self.moras,nv),(self.right_tones,sum(x in VOWELS for x in self.right))):
            if len({i for i,_ in data})!=len(data) or any(not 0<=i<size for i,_ in data):
                raise IntegrationError('invalid vowel coordinates')
    @classmethod
    def from_text(cls, stem, *, right='', affix=None, **kwargs):
        return cls(parse(stem,'devanagari'),parse(right,'devanagari') if right else (),affix,**kwargs)
    @property
    def stem(self):return render(self.base,'devanagari')
    @property
    def right_text(self):return render(self.right,'devanagari') if self.right else ''
    @property
    def surface(self):
        # A pending instructional affix is deliberately not printable.
        if self.affix and self.affix.sounds is None:return None
        return render(self.base+(self.affix.sounds if self.affix else ())+self.right,'devanagari')
    def context(self, *, evidence, **facts):
        reserved={'stem','a','right','tones'}&facts.keys()
        if reserved:raise IntegrationError('state owns '+','.join(sorted(reserved)))
        tags=frozenset(facts.pop('tag',()))|self.facts
        nv=sum(x in VOWELS for x in self.base)
        tones=dict(self.tones)
        return Context(self.stem,a=self.affix.name if self.affix and not self.affix.elided else '',
                       right=self.right_text,tones=tuple(tones[i] for i in range(nv)) if len(tones)==nv else None,
                       evidence=evidence,tag=tags,**facts)

    def licensing_context(self, *, relation, evidence, **facts):
        if {'stem','affix'}&facts.keys():raise IntegrationError('state owns stem and affix')
        tags=frozenset(facts.pop('tags',()))|self.facts
        return al.Context(self.stem,relation,affix=self.affix.name if self.affix and not self.affix.elided else '',
                          tags=tags,evidence=evidence,**facts)

@dataclass(frozen=True)
class Instruction:
    form: Upadesa
    evidence: str
    def __post_init__(self):
        if not self.evidence.strip():raise IntegrationError('instruction evidence required')

class InstructionBook:
    def __init__(self, forms=()):
        pairs=tuple(forms)
        if len({k for k,_ in pairs})!=len(pairs):raise IntegrationError('duplicate instruction')
        self.forms=MappingProxyType(dict(pairs))
    def get(self,name,kind):
        item=self.forms.get(name)
        if item is None or item.form.kind!=kind:
            raise UnresolvedDerivation('instruction not licensed: '+name+' ('+kind+')')
        return item
    def materialize(self,state):
        if not state.affix or state.affix.sounds is not None:return state
        form=self.get(state.affix.name,'pratyaya').form
        return replace(state,affix=replace(state.affix,sounds=delete_markers(form)))

# Only existing analysed technical augments; no generic marker stripping by spelling.
DEFAULT_BOOK=InstructionBook((
    ('इट्',Instruction(Upadesa(('i','ṭ'),'agama'),'7.2.35 / 1.1.46')),
    ('ईट्',Instruction(Upadesa(('ī','ṭ'),'agama'),'7.3.93 / 1.1.46')),
    ('नुट्',Instruction(Upadesa(('n','u','ṭ'),'agama',nasalized=(1,)),'existing affixes.nuṭ / 1.1.46')),
    ('नुम्',Instruction(Upadesa(('n','u','m'),'agama',nasalized=(1,)),'existing affixes.num / 1.1.47')),
    ('सुट्',Instruction(Upadesa(('s','u','ṭ'),'agama',nasalized=(1,)),'7.1.52 / 1.1.46')),
))

@dataclass(frozen=True)
class BlockBinding:
    rule: str
    value: str
    targets: tuple[str,...]
    evidence: str

@dataclass(frozen=True)
class FactBinding:
    rule: str
    action: str
    value: str
    tag: str
    evidence: str

@dataclass(frozen=True)
class Stage:
    name: str
    rules: tuple[str,...]
    evidence: str
    required: bool=False
    materialize_before: bool=False
    def __post_init__(self):
        if not self.name or not self.evidence.strip() or not self.rules or len(set(self.rules))!=len(self.rules):
            raise IntegrationError('distinct rules, stage name and evidence required')
        if any(r not in registry() for r in self.rules):
            raise IntegrationError('stage contains non-row handler; use an explicit adapter')
        if set(self.rules)&INSTRUCTION_RULES:raise IntegrationError('reader-bound metarule belongs in InstructionPlan')
        if len({is_tripadi(r) for r in self.rules})!=1:raise IntegrationError('mixed visibility domains')

@dataclass(frozen=True)
class Step:
    stage: str
    rule: str
    before: State
    after: State
    events: tuple[Event,...]
    defeated: tuple[str,...]=()
    evidence: str=''
    grounds: tuple[Ground,...]=()
    scope_sources: tuple[str,...]=()
    instruction_receipts: tuple=()

@dataclass(frozen=True)
class Result:
    initial: State
    state: State
    trace: tuple[Step,...]
    pending: str | None=None
    pre_tripadi: State | None=None
    instruction_trace: tuple=()
    @property
    def completed(self):return self.pending is None
    def visible_at(self,rule):
        if self.pre_tripadi is None:return self.state
        snapshot=self.pre_tripadi
        if not is_tripadi(rule):return snapshot
        for step in self.trace:
            if is_tripadi(step.rule) and rule_key(step.rule)<rule_key(rule):snapshot=step.after
        return snapshot

def _merge_annotations(old,new):
    result=dict(old);result.update(new);return tuple(sorted(result.items()))

def _affix_target(s,e):
    if s.affix is None or s.affix.elided:
        raise UnresolvedDerivation('affix target absent: '+e.rule)
    if e.target and e.action in {'replace_affix','elide_affix','augment_affix'} and e.target!=s.affix.name:
        raise UnresolvedDerivation('stale affix target: '+e.rule)

def _structural(s,e):
    """Interpret only validated target-owned structural instructions."""
    if e.action=='structural_instruction' and e.target=='affix_jh':
        _affix_target(s,e)
        a=s.affix.sounds
        if a is None or a.count('jh')!=1:raise UnresolvedDerivation('unique realized jh needed')
        repl={'jh_to_anta':('a','n','t','a'),'jh_to_a':('a',),'jh_to_at':('a','t')}.get(e.value)
        if repl is None:raise UnresolvedDerivation('unbound jh operation')
        # For the already source-bounded present-active jhi inventory the
        # realized substitute is ant; the teaching anta form is not an extra
        # surface vowel. Other jh contexts retain their bounded technical form.
        if e.rule=='7.1.3' and e.value=='jh_to_anta' and s.affix.name=='झि' and a==('jh','i'):
            repl=('a','n','t')
        i=a.index('jh');return replace(s,affix=replace(s.affix,sounds=a[:i]+repl+a[i+1:]))
    if e.action=='constraint' and e.value in {'nishtha_t_to_n','nishtha_t_to_k','nishtha_t_to_v','nishtha_t_to_m'}:
        _affix_target(s,e)
        a=s.affix.sounds
        if not a or a[0]!='t':raise UnresolvedDerivation('qualified initial nishtha t needed')
        return replace(s,affix=replace(s.affix,sounds=(e.value[-1],)+a[1:]))
    if e.action=='constraint' and e.value=='lengthen_it':
        # Do not guess the location of an it augment in the realized affix.
        raise UnresolvedDerivation('iṭ ownership coordinate required')
    raise UnresolvedDerivation('uninterpreted '+e.action+': '+e.value)

def _apply(s,e,book):
    action=e.action
    if action in {'record_instruction_decisions','rewrite_right_local','local_inflection','record_phoneme_relation','delete_owned_affix','record_pada'}:
        from .local_stages_038 import apply
        try:return apply(s,e)
        except ValueError as exc:raise UnresolvedDerivation(str(exc)) from exc
    if action=='record_span':
        a,b=map(int,e.target.split(':'))
        if e.stem!=s.stem or not 0<=a<b<=len(s.base):raise UnresolvedDerivation('stale span')
        return replace(s,spans=tuple(dict.fromkeys(s.spans+((e.rule,a,b,e.value),))))
    if action=='materialize_known_affix':
        if s.affix is None or s.affix.name!=e.target or s.affix.sounds is not None or s.affix.elided:raise UnresolvedDerivation('stale instructional affix')
        return replace(s,affix=replace(s.affix,sounds=e.segments))
    if action in sem.ACTIONS:
        try:return sem.apply(s,e)
        except ValueError as exc:raise UnresolvedDerivation(str(exc)) from exc
    if action in {'rewrite_segments','substitute_stem','fixed_form','truncate_after_vowel',
                  'reduplication','insert_before_ti','insert_base_augment','insert_boundary_augment',
                  'boundary_rewrite','select_and_substitute'}:
        # Empty rewrites cannot be projected to Context; keep them pending.
        p=e.segments if e.segments else parse(e.stem,'devanagari') if e.stem else ()
        if not p or not set(p)<=ALL:raise UnresolvedDerivation('unrealized or empty base')
        if action=='boundary_rewrite':
            if e.members!=(s.stem,s.right_text) or not s.right or (s.affix and not s.affix.elided):
                raise UnresolvedDerivation('boundary operands not adjacent')
            return replace(s,base=p,spans=(),right=(),tones=(),moras=(),right_tones=())
        if action=='insert_boundary_augment' and e.target=='following_initial':
            if not s.right or p[:len(s.base)]!=s.base or (s.affix and not s.affix.elided):
                raise UnresolvedDerivation('following initial target not adjacent')
            return replace(s,right=p[len(s.base):]+s.right,right_tones=())
        if action=='select_and_substitute':
            if s.affix and not s.affix.elided:raise UnresolvedDerivation('affix slot already occupied')
            return replace(s,base=p,spans=(),affix=AffixSlot(e.affix),tones=e.tones,moras=e.moras)
        return replace(s,base=p,spans=(),tones=e.tones,moras=e.moras)
    if action=='select':
        if s.affix and not s.affix.elided and s.affix.name!=e.affix:
            raise UnresolvedDerivation('affix slot already occupied')
        return s if s.affix and not s.affix.elided and s.affix.name==e.affix else replace(s,affix=AffixSlot(e.affix))
    if action=='elide_and_select':
        if not s.affix or s.affix.elided or e.target!=s.affix.name:raise UnresolvedDerivation('old affix absent')
        return replace(s,affix=AffixSlot(e.affix))
    if action=='compound_accent':
        if e.members!=(s.stem,s.right_text) or not s.right:raise UnresolvedDerivation('compound members changed')
        n=sum(x in VOWELS for x in s.base)
        return replace(s,tones=tuple((i,t) for i,t in e.tones if i<n),
                       right_tones=tuple((i-n,t) for i,t in e.tones if i>=n))
    if action=='replace_affix':
        _affix_target(s,e);return replace(s,affix=AffixSlot(e.affix))
    if action=='elide_affix':
        _affix_target(s,e);return replace(s,affix=AffixSlot(s.affix.name,(),True))
    if action in {'augment_base','augment_affix'}:
        item=book.get(e.affix,'agama')
        if action=='augment_affix':
            _affix_target(s,e)
            if s.affix.sounds is None:raise UnresolvedDerivation('materialize affix before augment')
            a=attach(s.affix.sounds,item.form,license_rule=e.rule)
            return replace(s,affix=replace(s.affix,sounds=a.output))
        a=attach(s.base,item.form,license_rule=e.rule)
        return replace(s,base=a.output,spans=(),tones=(),moras=())
    if action in {'designate','set_feature','select_voice'}:
        # Do not convert arbitrary designations into guard facts without an explicit binding.
        return s
    if action in {'accent','pluta','set_mora','mora_view'}:
        if e.stem!=s.stem:raise UnresolvedDerivation('accent operand changed')
        return replace(s,tones=_merge_annotations(s.tones,e.tones),moras=_merge_annotations(s.moras,e.moras))
    if action in {'retain','retain_junction'}:return s
    if action in {'constraint','structural_instruction'}:return _structural(s,e)
    raise UnresolvedDerivation('uninterpreted '+action+': '+e.value)

def _bundle(s,events,book,fact_bindings):
    # All events are proposals made against the same input. Apply disjoint
    # state deltas atomically; never overwrite a different same-channel delta.
    changes={}
    facts=set()
    for e in events:
        changed=_apply(s,e,book)
        binding=fact_bindings.get((e.rule,e.action,e.value))
        if binding is not None:facts.add(binding.tag)
        for field in ('base','right','affix','facts','tones','moras','right_tones','syntax','spans','instruction_decisions','phoneme_relations','pada_designated'):
            val=getattr(changed,field)
            if val!=getattr(s,field):
                if field=='spans' and field in changes:
                    changes[field]=tuple(dict.fromkeys(changes[field]+val));continue
                if field in changes and changes[field]!=val:
                    raise UnresolvedDerivation('overlapping event effects: '+field)
                changes[field]=val
    if {'base','affix','right'}&changes.keys():
        changes['pada_designated']=False
    if {'base','affix'}&changes.keys():
        changes['instruction_decisions']=tuple(x for x in s.instruction_decisions if not (x[1]=='base' and 'base' in changes or x[1]=='affix' and 'affix' in changes))
    if 'base' in changes:
        # An accent proposal against the previous stem cannot travel across
        # a simultaneous segment edit without independently bound coordinates.
        if any(e.action in {'accent','pluta','set_mora','mora_view'} for e in events):
            raise UnresolvedDerivation('additional accent coordinate binding required')
    if not {'base','right','affix'}&changes.keys():facts.update(s.facts)
    if 'base' in changes:
        if changes.get('spans'):raise UnresolvedDerivation('span cannot cross simultaneous base edit')
        changes['spans']=()
        changes['phoneme_relations']=()
    if {'base','right'}&changes.keys():
        if 'syntax' in changes:raise UnresolvedDerivation('semantic binding cannot cross simultaneous constituent edit')
        changes['syntax']=sem.Syntax()
    changes['facts']=frozenset(facts)
    return replace(s,**changes)

class Coordinator:
    def __init__(self,stages,*,grounds=(),blocks=(),fact_bindings=(),book=DEFAULT_BOOK,scopes=None,scope_keys=(),native_scopes=None,instruction_plan=None):
        self.stages=tuple(stages);self.book=book;
        if len({s.name for s in self.stages})!=len(self.stages):raise IntegrationError("duplicate stage name")
        self.scopes=scopes;self.scope_keys=dict(scope_keys)
        if native_scopes is not None and not isinstance(native_scopes,NativeScopePlan):raise IntegrationError("typed native scope plan required")
        self.native_scopes=native_scopes
        self.grounds=tuple(grounds);self.precedence=ScopedPrecedence(self.grounds)
        blocks=tuple(blocks);fact_bindings=tuple(fact_bindings)
        self.blocks={(b.rule,b.value):b for b in blocks}
        if len({(b.rule,b.value) for b in blocks})!=len(blocks):raise IntegrationError('duplicate block evidence')
        planned={r for s in self.stages for r in s.rules}
        if instruction_plan is not None and not isinstance(instruction_plan,InstructionPlan):
            raise IntegrationError('typed instruction plan required')
        self.instruction_plan=instruction_plan
        self.planned=frozenset(planned)
        if instruction_plan:
            for use in instruction_plan.uses:
                if use.reader not in planned:raise IntegrationError('instruction reader not in plan')
                if use.effect=='precedence':
                    other=dict(use.facts).get('other')
                    if not any({use.reader,other}<=set(stage.rules) for stage in self.stages):
                        raise IntegrationError('precedence pair must occupy same stage')

        self.fact_bindings={(b.rule,b.action,b.value):b for b in fact_bindings}
        if len(self.fact_bindings)!=len(fact_bindings):raise IntegrationError('duplicate fact binding')
        for b in fact_bindings:
            if b.rule not in planned or b.action not in {'designate','set_feature','select_voice'} or not b.tag or not b.evidence.strip():
                raise IntegrationError('invalid fact binding')
        for b in self.blocks.values():
            if not b.evidence.strip() or not b.targets or b.rule not in planned or not set(b.targets)<=planned or b.rule in b.targets:
                raise IntegrationError('invalid block evidence')
        for g in self.grounds:
            if not g.explanation.strip() or not g.source.strip() or not any({g.winner,g.loser}<=set(stage.rules) for stage in self.stages):
                raise IntegrationError('invalid precedence ground')
        if self.scope_keys and scopes is None:raise IntegrationError('scope registry required')
        for k,v in self.scope_keys.items():
            if k not in planned:raise IntegrationError('unknown scoped rule')
            scopes.resolve(v)
        previous=None
        for stage in self.stages:
            trip=is_tripadi(stage.rules[0])
            if trip:
                if stage.materialize_before:raise IntegrationError('materialize before Tripadi')
                if len(stage.rules)!=1:raise IntegrationError('Tripadi stages must be one rule pass')
                rk=rule_key(stage.rules[0])
                if previous is not None and rk<=previous:raise IntegrationError('Tripadi passes must be strictly ascending')
                previous=rk
            elif previous is not None:raise IntegrationError('pre-Tripadi stage after Tripadi')

    def _scope_sources(self,rid):
        return tuple(dict.fromkeys(b.source for b in self.native_scopes.bindings(rid))) if self.native_scopes else ()

    def run(self,state,context_for,*,choices=None,scope_facts=None,max_steps=256,instruction_context_for=None):
        """context_for(state, rule) supplies current facts; choice keys (stage,rule).
        Choice tuple selects an explicitly correlated subset of proposal indices.
        Empty tuple skips an entirely optional candidate. No automatic default.
        """
        if max_steps<1:raise IntegrationError('positive step limit required')
        initial=state;trace=[];instruction_trace=[];pre=None;history=None
        choices={} if choices is None else choices
        try:
            for stage in self.stages:
                trip=is_tripadi(stage.rules[0])
                if stage.materialize_before:
                    realized=self.book.materialize(state)
                    if realized!=state:
                        if len(trace)>=max_steps:raise UnresolvedDerivation('step limit reached')
                        item=self.book.get(state.affix.name,'pratyaya')
                        event=Event('1.3.9','affix_materialize',state.affix.name,state.stem,affix=state.affix.name,evidence=item.evidence)
                        trace.append(Step(stage.name,'1.3.9',state,realized,(event,),evidence=item.evidence));state=realized
                if trip and pre is None:
                    pre=state;history=EditHistory(state.base)
                todo=set(stage.rules);applied=False
                while todo:
                    candidates={};evaluations={}
                    for rid in sorted(todo,key=rule_key):
                        if rid in self.scope_keys:
                            if scope_facts is None:raise UnresolvedDerivation('scope evidence required: '+rid)
                            if not self.scopes.matches(self.scope_keys[rid],scope_facts(state,rid)):continue
                        if self.native_scopes is not None and self.native_scopes.bindings(rid):
                            if scope_facts is None:raise UnresolvedDerivation("native scope evidence required: "+rid)
                            try:
                                if not self.native_scopes.matches(rid,scope_facts(state,rid)):continue
                            except ScopeError as exc:raise UnresolvedDerivation(str(exc)) from exc
                        evaluation=None
                        if self.instruction_plan and self.instruction_plan.for_reader(rid):
                            try:evaluation=self.instruction_plan.evaluate(state,rid,tuple(trace),self.planned)
                            except (KeyError,ValueError,TypeError) as exc:raise UnresolvedDerivation('instruction '+rid+': '+str(exc)) from exc
                            instruction_trace.extend(evaluation.receipts)
                            if not evaluation.passed:continue
                            evaluations[rid]=evaluation
                        c=instruction_context_for(state,rid,evaluation.values) if evaluation is not None and instruction_context_for else context_for(state,rid)
                        active=state.affix.name if state.affix and not state.affix.elided else ''
                        module=registry()[rid][0].module
                        if module==sa.__name__:
                            valid=isinstance(c,sa.StageContext) and c.state==state
                            if rid not in sa.STAGE_RULES:raise UnresolvedDerivation('typed query, not state projection: '+rid)
                        elif module==al.__name__:
                            valid=isinstance(c,al.Context) and (c.stem,c.affix)==(state.stem,active)
                        elif module==ca.__name__:
                            valid=isinstance(c,ca.Compound) and (c.left.stem,c.right.stem,c.suffix)==(state.stem,state.right_text,active)
                        else:
                            valid=isinstance(c,Context) and (c.stem,c.right,c.a)==(state.stem,state.right_text,active)
                            if valid and c.tones!=state.context(evidence=c.evidence).tones:
                                raise UnresolvedDerivation('stale or mismatched accent context: '+rid)
                        if not valid:raise UnresolvedDerivation('stale or mismatched context: '+rid)
                        try:ev=inspect_rule(rid,c)
                        except (ValueError,TypeError,KeyError) as exc:
                            if module!=sa.__name__:raise
                            raise UnresolvedDerivation(str(exc)) from exc
                        if not ev:continue
                        if evaluation is not None and evaluation.optional:
                            ev=tuple(replace(e,optional=True) for e in ev)
                        key=(stage.name,rid)
                        if rid=='1.1.7' and module==sa.__name__:
                            if key in choices and tuple(choices[key])!=tuple(range(len(ev))):raise UnresolvedDerivation('cluster spans are cumulative')
                        elif key in choices:
                            idx=choices[key]
                            if not idx and not all(e.optional for e in ev):raise UnresolvedDerivation('mandatory candidate cannot be skipped: '+rid)
                            if len(set(idx))!=len(idx) or any(type(i)!=int or not 0<=i<len(ev) for i in idx):raise UnresolvedDerivation('invalid choice: '+rid)
                            ev=tuple(ev[i] for i in idx)
                        elif len(ev)>1 or any(e.optional for e in ev):
                            raise UnresolvedDerivation('explicit alternative/composite choice required: '+rid)
                        if ev:candidates[rid]=ev
                    if not candidates:break
                    if len(trace)>=max_steps:raise UnresolvedDerivation('step limit reached')
                    # A prohibition is meaningful only with an explicit local target map.
                    block_ids=[rid for rid,es in candidates.items() if any(e.action=='block' for e in es)]
                    if block_ids:
                        rid=block_ids[0];es=candidates[rid]
                        if any(e.action!='block' for e in es):raise UnresolvedDerivation('mixed block bundle')
                        defeated=set()
                        for e in es:
                            b=self.blocks.get((rid,e.value))
                            if b is None and rid in {'2.3.69','2.3.70'} and e.value in {'2.3.65','2.3.66'}:
                                b=BlockBinding(rid,e.value,(e.value,),e.evidence)
                            if b is None:raise UnresolvedDerivation('unbound prohibition: '+rid+' '+e.value)
                            if not set(b.targets)<=set(stage.rules):raise UnresolvedDerivation('block target outside stage')
                            defeated.update(b.targets)
                        trace.append(Step(stage.name,rid,state,state,es,tuple(sorted(defeated,key=rule_key)),stage.evidence,scope_sources=self._scope_sources(rid),instruction_receipts=evaluations[rid].receipts if rid in evaluations else ()))
                        todo.difference_update(defeated|{rid});applied=True;continue
                    # Dynamic vipratiṣedha grounds participate only when both
                    # qualified candidates are simultaneously present.
                    dynamic=tuple(dict.fromkeys(g for ev in evaluations.values() for g in ev.grounds
                                                if g.winner in candidates and g.loser in candidates))
                    try:precedence=ScopedPrecedence(self.grounds+dynamic) if dynamic else self.precedence
                    except ValueError as exc:raise UnresolvedDerivation('conflicting precedence instructions') from exc
                    if len(candidates)>1:
                        winners=[rid for rid in candidates if all(other==rid or (rid,other) in precedence.policy.overrides for other in candidates)]
                        if len(winners)!=1:raise UnresolvedDerivation('unresolved simultaneous rules: '+','.join(candidates))
                        rid=winners[0];defeated=tuple(other for other in candidates if other!=rid)
                    else:rid=next(iter(candidates));defeated=()
                    es=candidates[rid];after=_bundle(state,es,self.book,self.fact_bindings)
                    if trip and after.base!=state.base:
                        visible=tuple(t.sound for t in history.view(rid).tokens)
                        if visible!=state.base:raise UnresolvedDerivation('inconsistent Tripadi view')
                        # Compute actual changed half-open span, preserving unchanged anchors.
                        a=0
                        while a<min(len(state.base),len(after.base)) and state.base[a]==after.base[a]:a+=1
                        b=0
                        while b<min(len(state.base)-a,len(after.base)-a) and state.base[len(state.base)-1-b]==after.base[len(after.base)-1-b]:b+=1
                        history.edit(rid,a,len(state.base)-b,after.base[a:len(after.base)-b])
                    used=tuple(g for other in defeated for g in precedence._path(rid,other))
                    trace.append(Step(stage.name,rid,state,after,es,defeated,stage.evidence,used,self._scope_sources(rid),evaluations[rid].receipts if rid in evaluations else ()))
                    state=after;todo.difference_update(set(defeated)|{rid});applied=True
                if stage.required and not applied:raise UnresolvedDerivation('required stage produced no accepted event: '+stage.name)
        except UnresolvedDerivation as exc:
            return Result(initial,state,tuple(trace),str(exc),pre,tuple(instruction_trace))
        return Result(initial,state,tuple(trace),None,pre,tuple(instruction_trace))

def coverage():
    idx=registry()
    scopes=native_scope_owners()
    special=set(sa.adapters())
    categories=(sa.STAGE_RULES,scopes,INSTRUCTION_RULES)
    if not set().union(*categories)<=special or sum(map(len,categories))!=len(set().union(*categories)):
        raise IntegrationError('overlapping or unknown specialized execution category')
    pending=special-set().union(*categories)
    return {'ids':len(idx),'definitions':sum(map(len,idx.values())),
            'stage_registered':len(idx)-len(sa.adapters())+len(sa.STAGE_RULES),
            'native_scope_owners':len(native_scope_owners()),
            'instruction_operators':len(INSTRUCTION_RULES),
            'specialized_queries_only':len(pending),
            'families':dict(Counter(v[0].module.rsplit('.',1)[-1] for v in idx.values()))}
