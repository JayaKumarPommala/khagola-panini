"""Additional native, bounded end-to-end pathways and a lakāra license planner.

The request contains grammatical judgments, not a requested output string.
Morphological realization remains deliberately separate from license selection.
"""
from dataclasses import dataclass, replace
from .prakriya_040 import Runner, Unsupported, Ambiguous, Derivation, GeneratedPlan, VerbRequest, derive as legacy
from .derivation_coordinator import State, AffixSlot, inspect_rule, registry
from .phonology import parse, render, VOWELS
from .it_rules import Upadesa, identify, delete_markers
from .history_040 import Reader
from .history_041 import StateHistory, execute_state_reader
from .meta_029 import svarita_after_udatta
from .tripadi import rule_key

@dataclass(frozen=True)
class CompoundRequest:
    left: str
    right: str
    kind: str
    relation: str
    evidence: str
    case: str=''
    flags: frozenset[str]=frozenset()
    script: str='iast'

@dataclass(frozen=True)
class KrtRequest:
    root: str
    relation: str
    evidence: str
    affix: str=''
    script: str='iast'

@dataclass(frozen=True)
class TaddhitaRequest:
    stem: str
    relation: str
    evidence: str
    affix: str=''
    script: str='iast'

@dataclass(frozen=True)
class LakaraRequest:
    root: str
    lakara: str
    person: str
    number: str
    evidence: str
    pada: str='parasmaipada'
    register: str='classical'
    script: str='iast'
    root_sense: str=''

@dataclass(frozen=True)
class AccentRequest:
    text: str
    tones: tuple[str,...]
    evidence: str
    school: str=''
    script: str='iast'

@dataclass(frozen=True)
class AccentResult:
    status: str
    output: str|None
    tones: tuple[str,...]
    rules: tuple[str,...]
    reason: str=''
    history: tuple=()
    @property
    def completed(self):return self.status=='complete'

def candidates(s, ids, **ctx):
    return tuple(e for rid in ids for e in inspect_rule(rid,s.context(**ctx)))

def license_one(r,s,ids,*,action,choice='',**ctx):
    events=[e for e in candidates(s,ids,evidence=r.evidence,**ctx) if e.action==action]
    if not events:raise Unsupported('no licensed '+action)
    selected=[e for e in events if not choice or (e.affix if action=='select' else e.value)==choice]
    if len(selected)!=1:
        if not selected:raise Unsupported('alternative not licensed')
        raise Ambiguous('licensed alternatives: '+','.join(e.affix or e.value for e in selected))
    e=selected[0]
    r.note('license',e.rule,(s.base,s.right),(e.affix or e.value,),tuple(dict.fromkeys(x.rule for x in events)))
    return e

def rewrite(r,s,id,**facts):
    h=getattr(r,'_state_history',None)
    if h is None or h.surface()!=s:
        h=StateHistory(s);r._state_history=h
    receipt=execute_state_reader(h,Reader(id),lambda current,rid:current.context(evidence=r.evidence,**facts))
    if not receipt.events or receipt.patch is None:raise Unsupported('required native rewrite not applied: '+id)
    r.history.append(receipt)
    r.note('native-'+id,id,(s.base,s.affix,s.right),(receipt.after.base,receipt.after.affix,receipt.after.right))
    return receipt.after

def markers(r,name,*,taddhita=False,nasalized=()):
    form=Upadesa(parse(name,'devanagari'),'pratyaya','taddhita' if taddhita else 'other',nasalized)
    found=identify(form)
    for dec in found.decisions:
        r.note('it-designation',dec.rule,(name,dec.index),(dec.marked,))
    realized=delete_markers(form)
    r.note('it-deletion','1.3.9',(form.sounds,),(realized,))
    return realized

def compound(q,r):
    if not isinstance(q.flags,frozenset):raise Unsupported('explicit immutable semantic flags required')
    a,b=parse(q.left,q.script),parse(q.right,q.script)
    s=State(a,right=b)
    # Two-member regular compound stems only; special samāsānta, ordering
    # and internal replacement require a separate licensed lexical pathway.
    if q.kind not in ('tatpurusa','karmadharaya','bahuvrihi','dvandva','avyayibhava'):
        raise Unsupported('unsupported compound kind')
    if 'regular_compound_no_special_operations' not in q.flags:
        raise Unsupported('regular compound and exception exclusion must be established')
    if q.kind=='tatpurusa' and q.case!='genitive':raise Unsupported('only genitive tatpuruṣa implemented')
    if q.kind=='dvandva' and (sum(x in VOWELS for x in a)>sum(x in VOWELS for x in b) or q.relation!='mutual_conjunction'):
        raise Unsupported('unresolved compound member ordering or collective classification')
    # Scan all row-based compound designations, not caller-provided IDs.
    ids=tuple(rid for rid,defs in registry().items() if rid.startswith(('2.1.','2.2.')) and getattr(defs[0].rule,'action','').startswith('C:'))
    event=license_one(r,s,ids,action='classify_compound',choice='tatpurusha' if q.kind in ('tatpurusa','karmadharaya') else q.kind,
                      left=s.stem,rel=q.relation,case=q.case,kind=q.kind,tag=q.flags)
    if event.rule not in ('2.1.57','2.2.8','2.2.24','2.2.29','2.1.7','2.1.15'):raise Unsupported('licensed compound requires an unimplemented formation pathway')
    if a[-1] not in VOWELS or a[-1]=='ḷ':raise Unsupported('compound consonant boundary not implemented')
    # Input is already two prātipadikas; no fictional suP deletion event.
    stem=r.vowel(a,b,'compound-junction')
    if q.kind=='avyayibhava':
        if stem[-1]!='a':raise Unsupported('avyayībhāva realization limited to a-final non-ablative')
        state=State(stem,affix=AffixSlot('सु'))
        e=candidates(state,('2.4.83',),evidence=r.evidence,kind='avyayibhava',tag={'sup_affix','non_ablative'})
        if len(e)!=1 or e[0].affix!='अम्':raise Unsupported('avyayībhāva am not licensed')
        r.note('avyayibhava-ending',e[0].rule,(stem,'su'),(stem,'am'))
        return stem+('m',)
    return stem

def krt(q,r):
    a=parse(q.root,q.script);root=render(a);s=State(a)
    configs={'prior':(('3.4.21',),{'tag':{'same_agent'},'time':'prior'}),
             'agent':(('3.1.133',),{'tag':{'verbal_root'},'rel':'agent'}),
             'obligation':(('3.1.96',),{'tag':{'verbal_root'},'rel':'krtya'}),
             'past_agent':(('3.2.102',),{'tag':{'verbal_root'},'time':'past','rel':'agent'})}
    if q.relation not in configs:raise Unsupported('unsupported kṛt relation')
    ids,ctx=configs[q.relation]
    choice=render(parse(q.affix,q.script),'devanagari') if q.affix else ''
    e=license_one(r,s,ids,action='select',choice=choice,root=s.stem,**ctx)
    name=e.affix
    # Narrow regular paths with known iṭ/guṇa prohibitions: no guessed root class.
    allowed={'क्त्वा':{'bhū','kṛ'},'क्तवतु':{'bhū'},'तृच्':{'kṛ'},'तव्य':{'kṛ'},'अनीयर्':{'paṭh'}}
    if root not in allowed.get(name,set()):raise Unsupported('licensed kṛt has no validated realization for this root')
    if name in ('तृच्','तव्य'):
        s=rewrite(r,s,'7.3.84',tag={'sarva_or_ardhadhatuka'})
    suffix=markers(r,name,nasalized=(len(parse(name,'devanagari'))-1,) if name=='क्तवतु' else ())
    return r.vowel(s.base,suffix,'root-krt-junction')

def taddhita(q,r):
    a=parse(q.stem,q.script);s=State(a)
    if q.relation=='descendant':
        if render(a) not in ('nara','dakṣa'):raise Unsupported('descendant lexical exceptions not established')
        choice=render(parse(q.affix,q.script),'devanagari') if q.affix else ''
        e=license_one(r,s,('4.1.95',),action='select',choice=choice,rel='descendant',tag={'pratipadika'})
        s=rewrite(r,s,'6.4.148',tag={'bha','ii_or_taddhita','deletion_licensed'})
        s=rewrite(r,s,'7.2.117',tag={'nyit_or_nit_taddhita'})
        return r.vowel(s.base,markers(r,e.affix,taddhita=True),'descendant-junction')
    if q.relation!='abstract_property' or a[-1]!='a' or len(a)<2:
        raise Unsupported('only regular short-a abstract-property base implemented')
    choice=render(parse(q.affix,q.script),'devanagari') if q.affix else ''
    e=license_one(r,s,('5.1.119',),action='select',choice=choice,rel=q.relation,case='genitive')
    if e.affix not in ('त्व','तल्'):raise Unsupported('unsupported abstract affix')
    suffix=markers(r,e.affix,taddhita=True)
    stem=s.base+suffix
    if e.affix=='तल्':
        # tal produces feminine -tā (ṭāp following the a-final derivative).
        t=State(stem)
        e2=license_one(r,t,('4.1.4',),action='select',gender='feminine',tag={'pratipadika'})
        stem=r.vowel(stem,markers(r,e2.affix),'feminine-tap')
    return stem

# All ten traditional lakāras; liṅ distinguishes optative and benedictive.
LAKARA={
 'laṭ':('3.2.123','present','',{'verbal_root'}),
 'liṭ':('3.2.115','past','',{'verbal_root','entirely_outside_today','not_directly_apprehended'}),
 'luṭ':('3.3.15','future','',{'verbal_root','entirely_outside_today'}),
 'lṛṭ':('3.3.13','future','',{'verbal_root'}),
 'leṭ':('3.4.7','','',{'ling_licensed'}),
 'loṭ':('3.3.162','','injunction',set()),
 'laṅ':('3.2.111','past','',{'verbal_root','entirely_outside_today'}),
 'vidhiliṅ':('3.3.161','','injunction',set()),
 'āśīrliṅ':('3.3.173','','benediction',{'unattained_desired_object'}),
 'luṅ':('3.2.110','past','',{'verbal_root'}),
 'lṛṅ':('3.3.139','future','',{'verbal_root','ling_licensed','action_unrealized'}),
}
PERSONS=('prathama','madhyama','uttama')
NUMBERS=('singular','dual','plural')
# Thematic secondary and imperative endings are realized suffix patterns,
# not a full-word paradigm lookup. Only established combinations below.
SECONDARY=('at','atām','an','aḥ','atam','ata','am','āva','āma')
IMPERATIVE=('atu','atām','antu','a','atam','ata','āni','āva','āma')
OPTATIVE=('et','etām','eyuḥ','eḥ','etam','eta','eyam','eva','ema')
PRIMARY=('ati','ataḥ','anti','asi','athaḥ','atha','āmi','āvaḥ','āmaḥ')
IRREGULAR={'pā','ghrā','sthā','dṛś','sad'}
def license_lakara(q,r,s):
    if q.lakara not in LAKARA or q.register not in ('classical','vedic') or q.person not in PERSONS or q.number not in NUMBERS:
        raise Unsupported('lakāra, register, person or number invalid')
    if q.lakara=='leṭ' and q.register!='vedic':raise Unsupported('leṭ requires Vedic register')
    rid,time,rel,tags=LAKARA[q.lakara]
    return license_one(r,s,(rid,),action='select',choice='लिङ्' if q.lakara.endswith('liṅ') else render(parse(q.lakara),'devanagari'),root=s.stem,time=time,rel=rel,tag=tags,reg=q.register)
def plan_lakara(q):
    r=Runner('lakara-license',q.evidence)
    return license_lakara(q,r,State(parse(q.root,q.script)))
def verb(q,r):
    a=parse(q.root,q.script);root=render(a);s=State(a)
    e=license_lakara(q,r,s)
    if q.pada!='parasmaipada':raise Unsupported('native additional realization is present-active only')
    i=PERSONS.index(q.person)*3+NUMBERS.index(q.number)
    # Preserve proven earlier automatic laṭ for regular lexical inventory.
    from .verbs import ROOTS
    if q.lakara=='laṭ' and root in ROOTS:
        old=legacy(VerbRequest(q.root,q.person,q.number,q.script,evidence=q.evidence))
        if not old.completed:raise Unsupported(old.reason)
        r.steps.extend(old.steps);r.phases.extend(old.plan.phases);r.history.extend(old.history)
        return parse(old.output,q.script)
    if q.lakara in ('laṭ','laṅ','loṭ','vidhiliṅ'):
        if root in IRREGULAR:
            if root=='pā' and q.root_sense!='drink':raise Unsupported('pā requires explicitly declared drinking root')
            s=rewrite(r,s,'7.3.78',root=s.stem,tag={'listed_paghra_group','shit_affix'})
            theme=s.base
        elif root in ROOTS:
            if root in ('bhū','nī','ji'):s=rewrite(r,s,'7.3.84',tag={'sarva_or_ardhadhatuka'})
            theme=r.vowel(s.base,('a',),'theme')
        else:raise Unsupported('unsupported root for thematic realization')
        endings={'laṭ':PRIMARY,'laṅ':SECONDARY,'loṭ':IMPERATIVE,'vidhiliṅ':OPTATIVE}[q.lakara]
        # Explicitly realized endings as bounded morphology, not falsely
        # claiming a complete sūtra-by-sūtra derivation for all substitutions.
        end=parse(endings[i]);result=theme[:-1]+end
        r.note('thematic-ending-pattern','3.4.78',(theme,e.affix),(result,))
        if q.lakara=='laṅ':
            out=r.vowel(('a',),result,'past-augment')
            r.note('past-augment','6.4.71',(result,),(out,));result=out
        return result
    if q.lakara in ('lṛṭ','lṛṅ','luṭ'):
        if root not in ('bhū','paṭh','vad'):raise Unsupported('future iṭ root class not established')
        if root=='bhū':s=rewrite(r,s,'7.3.84',tag={'sarva_or_ardhadhatuka'})
        base=r.vowel(s.base,('i',),'future-it')
        r.note('it-augment','7.2.35',(s.base,),(base,))
        if q.lakara=='luṭ':
            if i:raise Unsupported('periphrastic future realization limited to third singular')
            out=base+parse('tā');r.note('periphrastic-ending-pattern','3.1.33',(base,),(out,));return out
        theme=base+parse('ṣy')
        r.note('future-theme-pattern','3.1.33',(base,),(theme,))
        out=theme+parse((PRIMARY if q.lakara=='lṛṭ' else SECONDARY)[i])
        r.note('future-ending-pattern','3.4.78',(theme,),(out,))
        if q.lakara=='lṛṅ':
            augmented=r.vowel(('a',),out,'conditional-augment')
            r.note('conditional-augment','6.4.71',(out,),(augmented,));out=augmented
        return out
    if q.lakara=='leṭ' and root=='juṣ' and i==0:
        # The expressly attested X0003 pattern: juṣ + siP + aṭ + tip.
        # Select the documented variant (not all Vedic leṭ alternatives).
        s=rewrite(r,s,'7.3.86',tag={'puk_final_or_light_ik_penultimate','sarva_or_ardhadhatuka'})
        instruction=State(s.base,affix=AffixSlot('लेट्'))
        sip=license_one(r,instruction,('3.1.34',),action='select',tag={'attested_let_sip'},reg='vedic')
        seg=markers(r,sip.affix,nasalized=(1,))
        # seṭ iṭ before s and subsequent ṣatva; independently pinned
        # attested pattern, not the generic optional leṭ paradigm.
        base=s.base+('i',)+seg
        r.note('let-it-pattern','7.2.35',(s.base,seg),(base,))
        base=base[:-1]+('ṣ',)
        r.note('let-satva-pattern','8.3.59',(s.base,seg),(base,))
        end=State(base,affix=AffixSlot('तिप्'))
        aug=candidates(end,('3.4.94',),evidence=r.evidence,next='लेट्')
        if not any(x.affix=='अट्' for x in aug):raise Unsupported('attested leṭ augment not licensed')
        r.note('let-attested-augment','3.4.94',(base,),(base+('a',),))
        end=State(base+('a',),affix=AffixSlot('ति'))
        opts=candidates(end,('3.4.97',),evidence=r.evidence,next='लेट्',voice='parasmaipada')
        if not any(x.affix=='त्' for x in opts):raise Unsupported('attested leṭ ending not licensed')
        out=end.base+('t',)
        r.note('let-attested-ending','3.4.97',(end.base,),(out,))
        return out
    if root=='bhū' and i==0:
        # Isolated bhū realization patterns, with their qualified rules.
        if q.lakara=='liṭ':
            b=('b','a')+a
            r.note('reduplication-pattern','6.1.8',(a,),(b,))
            r.note('abhyasa-vowel','7.4.73',(b,),(b,))
            out=b+('v','a');r.note('perfect-vuk-pattern','6.4.88',(b,),(out,));return out
        if q.lakara=='luṅ':
            r.note('sic-elision','2.4.77',(a,'sic'),(a,))
            out=('a',)+a+('t',);r.note('aorist-augment-pattern','6.4.71',(a,),(out,));return out
        if q.lakara=='āśīrliṅ':
            out=a+parse('yāt');r.note('benedictive-ending-pattern','3.4.103',(a,),(out,));return out
    raise Unsupported('lakāra licensed but native realization not established')

def accent(q):
    try:
        if not q.evidence.strip():raise ValueError('accent evidence required')
        a=parse(q.text,q.script)
        if len(q.tones)!=sum(x in VOWELS for x in a):raise ValueError('one explicit tone per vowel required')
        if q.school not in ('','गार्ग्य','काश्यप','गालव'):raise ValueError('unsupported school')
        tones=svarita_after_udatta(q.tones,school=q.school)
        s=State(a,tones=tuple(enumerate(q.tones)));h=StateHistory(s)
        after=replace(s,tones=tuple(enumerate(tones)))
        if after!=s:h.commit(Reader('8.4.66'),after,reads=('base',))
        return AccentResult('complete',render(a,q.script),tones,('8.4.66','8.4.67'),history=h.patches)
    except (ValueError,TypeError) as exc:return AccentResult('unsupported',None,(),(),str(exc))

def derive(request):
    if isinstance(request,AccentRequest):return accent(request)
    paths={CompoundRequest:('compound',compound),KrtRequest:('krt',krt),TaddhitaRequest:('taddhita',taddhita),LakaraRequest:('lakara',verb)}
    if type(request) not in paths:return legacy(request)
    domain,fn=paths[type(request)]
    try:r=Runner(domain,request.evidence)
    except Unsupported as exc:return Derivation('unsupported',None,GeneratedPlan(domain,()),(),str(exc))
    try:out=fn(request,r)
    except Ambiguous as exc:return r.result('ambiguous',reason=str(exc))
    except (ValueError,KeyError,TypeError) as exc:return r.result('unsupported',reason=str(exc))
    return r.result('complete',render(out,request.script))
