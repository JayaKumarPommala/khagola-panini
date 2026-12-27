"""Participant-local kāraka/vibhakti decisions and suP selection.

Only existing native dispositions are accepted. Context is explicitly supplied;
the participant is the current base, not inferred from sentence text.
"""
from dataclasses import dataclass, replace
from .context_proposals import Event
from .karaka import CaseDecision

ROLE_METHODS={'karaka.designate','contextual_rules.contextual_roles','karaka.causative_roles'}
CASE_METHODS={'karaka.select_case','contextual_rules.specific_cases','contextual_rules.particle_case',
              'karaka.special_case','karaka.governed_case','karaka.cause_case'}
METHODS=ROLE_METHODS|CASE_METHODS|{'contextual_rules.particle_designation','contextual_rules.genitive_prohibition','meta_028.sup',
                                    'samjna.pratipadika','samjna.number_tag'}

@dataclass(frozen=True)
class Syntax:
    roles: tuple[str,...]=()
    case: str=''
    particle: tuple[str,...]=()
    number: str=''
    nominal: bool=False
    def __post_init__(self):
        if not isinstance(self.roles,tuple) or len(set(self.roles))!=len(self.roles) or not set(self.roles)<={'kartṛ','karman','karaṇa','sampradāna','apādāna','adhikaraṇa','hetu'}:
            raise ValueError('invalid participant roles')
        if self.case not in ('','nominative','accusative','instrumental','dative','ablative','genitive','locative','vocative'):
            raise ValueError('invalid participant case')
        if not isinstance(self.particle,tuple) or len(self.particle) not in (0,2) or any(not isinstance(v,str) or not v for v in self.particle):
            raise ValueError('invalid linked particle')
        if self.number not in ('','singular','dual','plural') or type(self.nominal) is not bool:
            raise ValueError('invalid nominal features')

def project(rule,c,invoke,method):
    s=c.state; q=s.syntax; kw=dict(c.facts)
    def event(action,value='',members=(),affix='',optional=False):
        return Event(rule,action,value,s.stem,members=members,affix=affix,optional=optional,evidence=c.evidence)
    def call(*a,**k):return invoke(rule,*a,source_evidence=c.evidence,method=method,**k).result
    def context():
        from .contextual_rules import Context
        ctx=kw.pop('context')
        if not isinstance(ctx,Context):raise ValueError('typed participant context required')
        if q.roles and ctx.role!='other' and ctx.role not in q.roles:raise ValueError('context conflicts with committed participant role')
        if q.particle and ctx.governor and q.particle!=(ctx.governor,ctx.relation):raise ValueError('context conflicts with committed particle')
        return ctx
    def options(vals,action):
        vals=tuple(dict.fromkeys(vals))
        return tuple(event(action,value='|'.join(v) if isinstance(v,tuple) else v,optional=len(vals)>1) for v in vals)
    if method=='karaka.designate':
        out=call(kw.pop('facts'),**kw)
        return options(((x.role,) for x in out if x.rule==rule),'set_roles')
    if method=='contextual_rules.contextual_roles':
        out=call(context(),**kw)
        return options((v for x in out if x.rule==rule for v in x.alternatives),'set_roles')
    if method=='karaka.causative_roles':
        participant=kw.pop('participant')
        if participant not in ('instigator','original_agent'):raise ValueError('explicit causative participant required')
        out=call(evidence=c.evidence,**kw)
        roles=tuple(dict.fromkeys(x.role for who,x in out if who==participant and x.rule==rule))
        return options((roles,) if roles else (),'set_roles')
    if method=='contextual_rules.particle_designation':
        got=call(**kw)
        return (event('set_particle',members=(got.form,got.relation)),) if got and got.rule==rule else ()
    if method in CASE_METHODS:
        if method=='karaka.select_case':
            role=kw.pop('role',None)
            if role is None:
                if len(q.roles)!=1:raise ValueError('select one established role explicitly')
                role=q.roles[0]
            if q.roles and role not in q.roles:raise ValueError('case role contradicts committed designation')
            out=call(role,evidence=c.evidence,**kw)
        elif method in ('contextual_rules.specific_cases','contextual_rules.particle_case'):
            out=call(context(),**kw)
        else:out=call(evidence=c.evidence,**kw)
        if isinstance(out,CaseDecision):out=(out,)
        return options((o.case for d in (out or ()) if d.status=='assigned' for o in d.options if rule in o.rules),'set_case')
    if method=='contextual_rules.genitive_prohibition':
        got=call(context(),**kw)
        return (event('block',got.blocked),) if got and got.rule==rule else ()
    if method=='samjna.pratipadika':
        got=call(**kw)
        return (event('set_nominal','prātipadika'),) if got and got.rule==rule else ()
    if method=='samjna.number_tag':
        got=call(**kw)
        names={'ekavacana':'singular','dvivacana':'dual','bahuvacana':'plural'}
        return (event('set_number',names[got.name]),) if got and got.rule==rule else ()
    if method=='meta_028.sup':
        if not q.case:raise ValueError('committed case required before suP selection')
        number=kw.pop('number',q.number)
        nominal=kw.pop('nominal_base',q.nominal)
        if q.number and number!=q.number:raise ValueError('number contradicts committed designation')
        if q.nominal and not nominal:raise ValueError('nominal status contradicts committed designation')
        if kw:raise ValueError('unexpected suP context')
        if q.case=='vocative':raise ValueError('vocative mapping remains outside seven-case suP adapter')
        result=call(q.case,number,nominal_base=nominal)
        return (event('select',affix=result),) if result else ()
    raise ValueError('unsupported semantic method')

def apply(s,e):
    q=s.syntax
    new={'set_roles':('roles',tuple(e.value.split('|'))),'set_case':('case',e.value),
         'set_particle':('particle',e.members),'set_number':('number',e.value),
         'set_nominal':('nominal',True)}[e.action]
    name,value=new
    old=getattr(q,name)
    if old and old!=value:raise ValueError('conflicting participant '+name+'; explicit resolution required')
    return replace(s,syntax=replace(q,**{name:value}))

ACTIONS=frozenset(('set_roles','set_case','set_particle','set_number','set_nominal'))
