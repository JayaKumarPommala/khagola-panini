"""Automatic, bounded prakriyā builder from lexical and inflection requests.

No caller supplies rule IDs, expected outputs, or hand-written stage lists.
Phase schedules restrict candidate discovery to the independently mapped
domain. Actual rule-local adapters determine which candidate applies.
Unknown lexical classes/boundaries and conflicts are not guessed.
"""
from dataclasses import dataclass,replace
from .phonology import parse,render,VOWELS,CONSONANTS
from .derivation_coordinator import State,AffixSlot,Stage,Coordinator,specialized_context,inspect_rule
from .semantic_stages import Syntax
from .nominal_derivation import SUP,NUMBERS
from .nominals import EXTENDED_STEMS,BASIC_CASES
from .verbs import ROOTS,AFFIX_ENDINGS
from .affixes import instruction
from .it_rules import identify
from .local_stages_038 import MARKERS
from .sandhi import vowel_candidates
from .paribhasha import VOWEL_PRECEDENCE
from .history_040 import RuleHistory,Reader,execute_reader
from .stop_sandhi import PLACE,PALATAL
from .metarules import ting_designations
from .designations import grade_before
from .tripadi import rule_key
from . import karaka

@dataclass(frozen=True)
class NominalRequest:
    stem: str
    paradigm: str
    case: str
    number: str
    script: str='iast'
    evidence: str='caller-declared regular lexical class'

@dataclass(frozen=True)
class ParticipantRequest:
    stem: str
    paradigm: str
    number: str
    facts: tuple[karaka.Fact,...]
    expressed: bool
    construction: str
    evidence: str
    stem_only: bool=False
    case_choice: str|None=None
    script: str='iast'

@dataclass(frozen=True)
class VerbRequest:
    root: str
    person: str
    number: str
    script: str='iast'
    tense: str='laṭ'
    pada: str='parasmaipada'
    evidence: str='caller-declared present active class-1 root'

@dataclass(frozen=True)
class JunctionRequest:
    left: str
    right: str
    boundary: str
    samhita: bool=True
    protected: bool=False
    script: str='iast'
    evidence: str='caller-declared adjacent operands'

@dataclass(frozen=True)
class AppliedStep:
    phase: str
    rule: str
    before: tuple
    after: tuple
    candidates: tuple[str,...]
    evidence: str

@dataclass(frozen=True)
class GeneratedPlan:
    domain: str
    phases: tuple[tuple[str,tuple[str,...]],...]

@dataclass(frozen=True)
class Derivation:
    status: str
    output: str|None
    plan: GeneratedPlan
    steps: tuple[AppliedStep,...]
    reason: str=''
    history: tuple=()
    @property
    def completed(self):return self.status=='complete'

class Unsupported(ValueError):pass
class Ambiguous(Unsupported):pass

def _parts(s):
    return (s.base,s.affix.name if s.affix else '', s.affix.sounds if s.affix else (),s.right)

class Runner:
    def __init__(self,domain,evidence):
        if not isinstance(evidence,str) or not evidence.strip():raise Unsupported('lexical or boundary evidence required')
        self.domain=domain;self.evidence=evidence;self.phases=[];self.steps=[];self.history=[]
    def phase(self,name,s,rules,provider,required=False):
        rules=tuple(rules);self.phases.append((name,rules))
        if not rules:return s
        # Real candidate discovery before coordinator application; a nonmatch
        # is not an application. Coordinator resolves accepted proposals.
        active=tuple(r for r in rules if inspect_rule(r,provider(s,r)))
        result=Coordinator((Stage(name,rules,self.evidence,required),)).run(s,provider)
        if not result.completed:raise Unsupported(result.pending)
        for step in result.trace:
            self.steps.append(AppliedStep(name,step.rule,_parts(step.before),_parts(step.after),active,self.evidence))
        return result.state
    def stage(self,name,s,rules,**facts):
        return self.phase(name,s,rules,lambda s,r:specialized_context(s,evidence=self.evidence,**facts))
    def note(self,phase,rule,before,after,candidates=None):
        self.phases.append((phase,tuple(candidates or (rule,))))
        self.steps.append(AppliedStep(phase,rule,before,after,tuple(candidates or (rule,)),self.evidence))
    def materialize(self,s,phase):
        if not s.affix:raise Unsupported('missing instructional affix')
        form=instruction(render(parse(s.affix.name,'devanagari')))
        # Marker decisions are independently computed by the actual instruction
        # module; retain and designate as distinct trace entries.
        for r in sorted({x.rule for x in identify(form).decisions},key=rule_key):
            s=self.stage(phase+'-marker-'+r,s,(r,),form=form,owner='affix')
        return s
    def vowel(self,a,b,phase,*,required=False,boundary='internal'):
        a,b=tuple(a),tuple(b)
        if not a or not b:return a+b
        proposals=vowel_candidates(a,b,boundary=boundary)
        if not proposals:
            if required or a[-1] in VOWELS and b[0] in VOWELS:raise Unsupported('unsupported vowel boundary')
            return a+b
        winner,decisions=VOWEL_PRECEDENCE.resolve(proposals,len(a+b))
        if winner is None:raise Unsupported('unresolved vowel candidates')
        out=a[:-1]+winner.replacement+b[1:]
        self.note(phase,winner.rule,(a,b),(out,),tuple(p.rule for p in proposals))
        return out
    def finalize(self,sounds,*,natva=True,owned_edits=()):
        h=RuleHistory(sounds)
        from .history_040 import HistoricalStep
        for rule,after in owned_edits:
            before=tuple(t.sound for t in h.surface());reader=Reader(rule)
            view=h.view(reader);edit=h.rewrite(reader,after)
            self.history.append(HistoricalStep(reader,tuple(t.sound for t in view.tokens),before,tuple(t.sound for t in h.surface()),tuple(e.rule for e in view.hidden),edit))
        def run(r,**facts):
            step=execute_reader(h,Reader(r),lambda s,r:specialized_context(s,evidence=self.evidence,**facts))
            self.history.append(step)
            self.phases.append(('pada-final-'+r,(r,)))
            if step.edit:self.steps.append(AppliedStep('pada-final',r,(step.surface_before,),
                         (step.surface_after,),(r,),self.evidence))
        if h.surface()[-1].sound=='s':
            run('8.2.66',pada_boundary=True,pause=True)
            run('8.3.15',pada_boundary=True,pause=True,ru_from_final_s=True)
        if natva:
            for r in ('8.4.1','8.4.2','8.4.37'):run(r,same_pada=True)
        return tuple(t.sound for t in h.surface())
    def result(self,status,output=None,reason=''):
        return Derivation(status,output,GeneratedPlan(self.domain,tuple(self.phases)),tuple(self.steps),reason,tuple(self.history))

def nominal(q,r):
    t=parse(q.stem,q.script);lemma=render(t)
    if q.paradigm not in ('masculine_a','neuter_a','feminine_ap') or q.case not in SUP or q.number not in NUMBERS:
        raise Unsupported('unsupported nominal paradigm or features')
    fem=q.paradigm=='feminine_ap'
    if len(t)<2 or t[-2] not in CONSONANTS or t[-1]!=('ā' if fem else 'a'):
        raise Unsupported('declared class conflicts with stem ending')
    if q.paradigm=='masculine_a' and q.case not in BASIC_CASES and lemma not in EXTENDED_STEMS:
        raise Unsupported('unlicensed non-basic masculine stem')
    # Explicit semantic request establishes case; number and nominal status
    # are committed by native designation handlers, not injected as outputs.
    s=State(t,syntax=Syntax(case=q.case))
    s=r.stage('nominal-status',s,('1.2.45',),meaningful=True,is_dhatu=False,is_affix=False)
    s=r.stage('number-designation',s,('1.4.21','1.4.22'),count={'singular':1,'dual':2,'plural':3}[q.number],literal_number=True)
    if q.case=='vocative':
        r.note('address-case','2.3.47',(q.case,),('first-case inventory',))
    s=r.stage('sup-selection',s,('4.1.2',))
    if not s.affix:raise Unsupported('no suP selected')
    s=r.materialize(s,'sup')
    facts=dict(paradigm=q.paradigm,case=q.case,number=q.number)
    s=r.stage('whole-suffix-substitution',s,('7.1.9','7.1.12','7.1.13','7.1.18','7.1.19','7.1.20','7.1.24'),**facts)
    s=r.stage('marker-deletion',s,('1.3.9',))
    if s.affix.sounds is None:raise Unsupported('unrealized suP')
    # Candidate schedules separate licensing, insertion, dependent reads and
    # coalescence. Same-phase conflicts fail rather than use numeric priority.
    for name,rules in (
        ('augment',('7.1.54','7.1.72','7.3.113')),
        ('locative-substitute',('7.3.116',)),
        ('dependent-lengthening',('6.4.3','6.4.8')),
        ('nominal-vowel',('7.3.102','7.3.103','7.3.104','7.3.105')),
        ('nominal-elision',('6.1.68','6.1.69','6.1.107','6.1.102')),
        ('vocative-vowel',('7.3.106',)),
        ('accusative-n',('6.1.103',)),
    ):
        s=r.stage(name,s,rules,**facts)
    s=r.stage('pada-designation',s,('1.4.14',),final_affix='suP')
    if not s.pada_designated:raise Unsupported('missing pada designation')
    ending=s.affix.sounds
    # yāṭ and its original ending retain a known junction internal to the
    # affix; it is not a second arbitrary interword sandhi.
    if fem and ending[:2]==('y','ā') and len(ending)>2 and ending[2] in VOWELS:
        ending=r.vowel(ending[:2],ending[2:],'yat-internal')
    out=r.vowel(s.base,ending,'anga-sup-junction')
    # Project the qualified affixal ṣatva into the same historical surface,
    # retaining its owned coordinates. No unrelated junction is flattened.
    retro=r.stage('retroflex-ending',s,('8.3.59',),**facts)
    edits=()
    if retro.affix.sounds!=s.affix.sounds:
        if out!=s.base+s.affix.sounds:raise Unsupported('retroflexion target lost at junction')
        edits=(('8.3.59',retro.base+retro.affix.sounds),)
    return r.finalize(out,owned_edits=edits)

def participant(q,r):
    if not isinstance(q.facts,tuple) or any(not isinstance(x,karaka.Fact) for x in q.facts):
        raise Unsupported('typed participant judgments required')
    if q.construction in karaka.SPECIAL:
        if q.facts or q.expressed or q.stem_only:raise Unsupported('special construction requires an independent context')
        decision=karaka.special_case(q.construction,evidence=q.evidence)
    else:
        designations=karaka.designate(q.facts)
        roles={x.role for x in designations}
        if len(roles)!=1:raise Ambiguous('no unique kāraka: '+', '.join(sorted(roles)))
        for item in designations:r.note('karaka-designation',item.rule,(q.stem,),(q.stem,item.role))
        decision=karaka.select_case(next(iter(roles)),expressed=q.expressed,construction=q.construction,
                                   evidence=q.evidence,stem_only=q.stem_only)
    if decision.status!='assigned' or not decision.options:raise Unsupported('case unresolved: '+decision.status)
    choices=tuple(x for x in decision.options if q.case_choice is None or x.case==q.case_choice)
    if len(choices)>1:raise Ambiguous('licensed cases: '+', '.join(x.case for x in choices))
    if not choices:raise Unsupported('requested alternative not licensed')
    option=choices[0]
    for rule in option.rules:r.note('case-selection',rule,(q.stem,),(q.stem,option.case),option.rules)
    return nominal(NominalRequest(q.stem,q.paradigm,option.case,q.number,q.script,q.evidence),r)

def verb(q,r):
    root=parse(q.root,q.script);lemma=render(root)
    if lemma not in ROOTS or q.person not in AFFIX_ENDINGS or q.number not in NUMBERS or q.tense!='laṭ' or q.pada!='parasmaipada':
        raise Unsupported('unsupported root, person, tense or voice')
    idx=tuple(AFFIX_ENDINGS).index(q.person)*3+NUMBERS.index(q.number)
    ending,_=ting_designations(q.pada,idx)
    r.note('ting-selection','3.4.78',(root,'laṭ'),(root,ending))
    # Root + theme has independent affix ownership until its junction closes.
    theme=State(root,affix=AffixSlot('शप्'))
    r.note('theme-selection','3.1.68',(root,ending),(root,'śap',ending))
    theme=r.materialize(theme,'shap')
    if lemma in ('bhū','nī','ji'):
        got=grade_before(root[-1],'guna',instruction('śap'),license_rule='7.3.84')
        if got.status!='applied':raise Unsupported('grade prohibition')
        theme=r.phase('root-grade',theme,('7.3.84',),lambda s,rid:s.context(evidence=r.evidence,tag={'sarva_or_ardhadhatuka'}),required=True)
    theme=r.stage('shap-deletion',theme,('1.3.9',))
    if not theme.affix.sounds:raise Unsupported('unrealized theme')
    base=r.vowel(theme.base,theme.affix.sounds,'root-theme-junction')
    s=State(base,affix=AffixSlot(render(parse(ending),'devanagari')))
    s=r.materialize(s,'ting')
    s=r.stage('ting-deletion',s,('1.3.9',))
    s=r.phase('jh-substitution',s,('7.1.3',),lambda s,rid:s.context(evidence=r.evidence,tag={'jh_affix'} if s.affix.sounds and 'jh' in s.affix.sounds else set()))
    s=r.stage('theme-lengthening',s,('7.3.101',),theme_is_shap=True)
    s=r.stage('pada-designation',s,('1.4.14',),final_affix='tiṄ')
    if s.affix.sounds is None or not s.pada_designated:raise Unsupported('unrealized finite ending')
    if s.base[-1]=='a' and s.affix.sounds[:1]==('a',) and ending=='jhi':
        # 6.1.97 licensed at the non-word-final thematic boundary.
        pair=State(s.base,right=s.affix.sounds)
        joined=r.phase('theme-ting-pararupa',pair,('6.1.97',),lambda s,rid:s.context(evidence=r.evidence,tag={'non_word_final','close_junction'}),required=True)
        out=joined.base+joined.right
    else:out=r.vowel(s.base,s.affix.sounds,'theme-ting-junction')
    return r.finalize(out,natva=False)

def junction(q,r):
    if q.boundary not in ('internal','external') or type(q.samhita) is not bool or type(q.protected) is not bool:
        raise Unsupported('explicit junction context required')
    a,b=parse(q.left,q.script),parse(q.right,q.script)
    if not q.samhita or q.protected:raise Unsupported('boundary protected or outside samhita')
    if a[-1] in VOWELS and b[0] in VOWELS:return r.vowel(a,b,'vowel-junction',required=True,boundary=q.boundary)
    if q.boundary!='external' or a[-1] not in PLACE or (b[0] not in VOWELS and b[0] not in PLACE and b[0] not in PALATAL):
        raise Unsupported('unsupported stop boundary')
    if b[0] in PLACE and {PLACE[a[-1]],PLACE[b[0]]}=={1,2} or b[0] in PALATAL and PLACE[a[-1]]!=2:
        raise Unsupported('unsupported place assimilation')
    # The compiled stop phase retains the delimiter across all passes.
    # Re-running the public stop entry point after palatalization would
    # reject the valid intermediate palatal; use actual compiled proposals.
    from .grammar_vm import core_grammar
    out,events=core_grammar().run(a+('#',)+b,context={'domain':'stop','pada_boundary':True,'samhita':True})
    h=RuleHistory(a+b)
    for event in events:
        rule=event.proposal.rule
        pre=tuple(x for x in event.before if x!='#');post=tuple(x for x in event.after if x!='#')
        reader=Reader(rule);view=h.view(reader)
        if tuple(t.sound for t in view.tokens)!=pre:raise Unsupported('stop reader history mismatch')
        edit=h.rewrite(reader,post)
        from .history_040 import HistoricalStep
        r.history.append(HistoricalStep(reader,pre,pre,post,tuple(x.rule for x in view.hidden),edit))
        r.note('stop-junction',rule,(event.before,),(event.after,))
    return tuple(x for x in out if x!='#')

def derive(request):
    """Build and execute a bounded plan; unsupported requests never return an invented form."""
    paths={NominalRequest:('nominal',nominal),ParticipantRequest:('participant',participant),VerbRequest:('verb',verb),JunctionRequest:('junction',junction)}
    if type(request) not in paths:raise TypeError('typed derivation request required')
    domain,fn=paths[type(request)]
    try:r=Runner(domain,request.evidence)
    except Unsupported as exc:return Derivation('unsupported',None,GeneratedPlan(domain,()),(),str(exc))
    try:out=fn(request,r)
    except Ambiguous as exc:return r.result('ambiguous',reason=str(exc))
    except (ValueError,KeyError,TypeError) as exc:return r.result('unsupported',reason=str(exc))
    return r.result('complete',render(out,request.script))
