"""Specialized native operations: explicit requests, exact provenance and safe edits.

The registry is frozen from the prior implementation ledger, not inferred from
Sanskrit text. A native invocation is not itself proof a rule fired. Composite
native paths can be queried but cannot be committed wholesale as a single rule.
"""
from dataclasses import dataclass, fields, is_dataclass
from functools import lru_cache
from importlib import import_module, resources
from types import MappingProxyType
from inspect import signature
import json
import re

@dataclass(frozen=True)
class Adapter:
    id: str
    methods: tuple[str, ...]

@lru_cache(maxsize=1)
def adapters():
    raw=json.loads(resources.files('sanskrit_engine').joinpath(
        'data/specialized_adapters_036.json').read_text(encoding='utf-8'))
    return MappingProxyType({rid:Adapter(rid,tuple(paths)) for rid,paths in raw.items()})

@dataclass(frozen=True)
class ScopeResult:
    inherited: tuple
    declared: tuple

@dataclass(frozen=True)
class Invocation:
    rule: str
    method: str
    evidence: str
    result: object
    reported_rules: frozenset[str]
    @property
    def rule_reported(self):
        """Native output explicitly cites the requested ID (possibly a block)."""
        return self.rule in self.reported_rules

def _rule_ids(obj):
    # Only returned values, not input arguments or licensing provenance.
    if is_dataclass(obj) and not isinstance(obj,type):
        for f in fields(obj):
            if f.name in {'rule','rules','placement_rule','supporting_rules'}:
                yield from _rule_values(getattr(obj,f.name))
            elif f.name not in {'license_rule','evidence','reason','justification','before','after','output'}:
                yield from _rule_ids(getattr(obj,f.name))
    elif isinstance(obj,(tuple,list)):
        # Some native functions return (decision, rule_id) explicitly.
        if len(obj)==2 and type(obj[0]) is bool and isinstance(obj[1],str):
            yield from _rule_values(obj[1])
        for child in obj:
            yield from _rule_ids(child)

def _rule_values(value):
    if isinstance(value,str) and re.fullmatch(r'\d+\.\d+\.\d+',value):
        yield value
    elif isinstance(value,(tuple,list)):
        for child in value:yield from _rule_values(child)

def invoke(rule, *args, source_evidence, method=None, **kwargs):
    """Call only a frozen native handler for this ID, with original typed operands.

    Returns original native result, even where no rule-specific provenance is
    emitted. The caller must not interpret a nonempty composite result as a
    successful application of the requested rule.
    """
    if not isinstance(source_evidence,str) or not source_evidence.strip():
        raise ValueError('explicit specialized context evidence required')
    adapter=adapters()[rule]
    if method is None:
        if len(adapter.methods)!=1:raise ValueError('choose the native path explicitly')
        method=adapter.methods[0]
    if method not in adapter.methods:raise ValueError('method not registered for rule')
    mod,name=method.split('.')
    module=import_module('.'+mod,__package__)
    fn=getattr(module,name)
    if mod.startswith('scope_bindings_'):
        if args or kwargs:raise ValueError('scope lookup is bound to the requested rule')
        args=(rule,)
    signature(fn).bind(*args,**kwargs)
    result=fn(*args,**kwargs)
    if mod.startswith("scope_bindings_"):
        definitions=module.ranges() if mod.endswith("028") else module.scopes()
        result=ScopeResult(result,tuple(x for x in definitions if x.rule_id==rule))
    ids=frozenset(_rule_ids(result))
    # These two phonological designations return names rather than rule tags.
    if method=='designations.designation':
        ids=frozenset({'1.1.1' if x=='vṛddhi' else '1.1.2' for x in result if x in {'vṛddhi','guṇa'}})
    return Invocation(rule,method,source_evidence,result,ids)

# Only these operations have a fully defined state coordinate projection.
ORIGINAL_STAGE_RULES=frozenset(('1.1.46','1.1.47','6.1.77','6.1.78','6.1.87','6.1.101',
                       '8.2.39','8.2.66','8.3.15','8.4.1','8.4.2','8.4.37',
                       '8.4.40','8.4.55'))

from . import semantic_stages as semantic
from . import coordinate_stages as coordinate
from . import local_stages_038 as local
SEMANTIC_STAGE_RULES=frozenset(r for r,a in adapters().items() if len(a.methods)==1 and a.methods[0] in semantic.METHODS)
STAGE_RULES=ORIGINAL_STAGE_RULES|SEMANTIC_STAGE_RULES|coordinate.RULES|local.RULES

@dataclass(frozen=True)
class StageContext:
    state: object
    evidence: str
    facts: tuple
    def __post_init__(self):
        if not isinstance(self.evidence,str) or not self.evidence.strip():
            raise ValueError('explicit specialized stage evidence required')

def stage_context(state, *, evidence, **facts):
    return StageContext(state,evidence,tuple(sorted(facts.items())))

def project(rule,c):
    """Apply only rule-specific, state-owned coordinates; never a composite path."""
    from .context_proposals import Event
    from .phonology import parse,render
    s=c.state
    kw=dict(c.facts)
    def event(action,segments=(),value=''):
        return Event(rule,action,value,s.stem,segments=segments,
                     members=(s.stem,s.right_text) if action=='boundary_rewrite' else (),
                     evidence=c.evidence)
    if rule in local.RULES:return local.project(rule,c,invoke)
    if rule in coordinate.RULES:return coordinate.project(rule,c,invoke)
    if rule in SEMANTIC_STAGE_RULES:
        return semantic.project(rule,c,invoke,adapters()[rule].methods[0])
    if rule not in STAGE_RULES:
        raise ValueError('specialized query requires its typed invoke API: '+rule)
    if s.tones or s.moras or s.right_tones:
        raise ValueError('accent and mora coordinate projection requires explicit ownership')
    if s.affix and not s.affix.elided:
        raise ValueError('specialized projection requires no unowned intervening affix')
    def call(*args,**kwargs):
        return invoke(rule,*args,source_evidence=c.evidence,**kwargs)
    if rule in {'1.1.46','1.1.47'}:
        got=call(s.base,**kw)
        return (event('rewrite_segments',got.result.output),) if got.rule_reported else ()
    if rule.startswith('6.1.'):
        if not s.right:raise ValueError('adjacent right operand required')
        if 'samhita' not in kw or 'boundary' not in kw or 'protected' not in kw:
            raise ValueError('explicit boundary, protection and samhita required')
        got=call(s.base,s.right,script='iast',**kw)
        if not got.rule_reported:return ()
        step=next(x for x in got.result.steps if x.rule==rule)
        return (event('boundary_rewrite',s.base[:-1]+step.output+s.right[1:]),)
    if rule in {'8.4.1','8.4.2','8.4.37'}:
        if s.right:raise ValueError('same-pada input must occupy a single base')
        got=call(s.base,**kw)
        current=s.base
        blocked=False
        for step in got.result[1]:
            if step.rule!=rule:continue
            # Rebase only an independent slot whose trigger and intervening
            # coordinates are identical to the native step's actual input.
            if current[step.trigger:step.slot+1]!=step.before[step.trigger:step.slot+1]:
                raise ValueError('earlier natva prerequisite not committed')
            if step.blocked:blocked=True
            else:current=current[:step.slot]+(step.after[step.slot],)+current[step.slot+1:]
        if current!=s.base:return (event('rewrite_segments',current),)
        return (event('retain',value='final_n_exclusion'),) if blocked else ()
    if rule in {'8.2.66','8.3.15'}:
        if s.right or kw.pop('pada_boundary',None) is not True or kw.pop('pause',None) is not True:
            raise ValueError('explicit pada and pause required')
        if rule=='8.2.66':
            if kw:raise ValueError('unexpected pause context')
            if s.base[-1]!='s':return ()
            out=call(render(s.base)).result[0]
        else:
            if kw.pop('ru_from_final_s',None) is not True or kw:
                raise ValueError('explicit final-s ru provenance required')
            if s.base[-1]!='r':return ()
            out=call(render(s.base[:-1]+('s',))).result[1]
        return (event('rewrite_segments',parse(out)),)
    # Stop sandhi native path retains boundary coordinates in each trace event.
    if not s.right:raise ValueError('adjacent right operand required')
    if 'script' in kw:raise ValueError('stage owns stop sandhi script')
    got=call(render(s.base),render(s.right),**kw)
    for step in got.result.trace:
        if step.rule!=rule:continue
        before=tuple(parse(x) for x in step.before.split(' + '))
        after=tuple(parse(x) for x in step.after.split(' + '))
        if before!=(s.base,s.right):raise ValueError('earlier stop prerequisite not committed')
        if after[1]!=s.right:raise ValueError('right-side mutation requires independent coordinate projection')
        return (event('rewrite_segments',after[0]),)
    return ()
