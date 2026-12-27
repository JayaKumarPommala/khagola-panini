"""Bounded native Kāla–Lakāra pipeline; source identities, never surface lookup.

Lexical stems and exceptional allomorphs are explicit, independently scoped
profiles. Unknown lexemes, optional branches and unsupported prayogas stop.
"""
from dataclasses import dataclass, replace
from .grammar_042 import RootRef, LexicalTinanta, compile_request
from .inventory_042 import root, root_inventory
from .lexical_native_042 import (ACTIVE, MIDDLE, THEMATIC, LA_MAP, PE, NU, MID,
                                 ACT, derive_lexical as legacy, pending)
from .advanced_041 import LakaraRequest, license_lakara, candidates
from .prakriya_040 import Runner, Unsupported
from .phonology import parse, render, VOWELS
from .derivation_coordinator import State, AffixSlot
from .history_041 import StateHistory
from .history_040 import Reader
from .context_proposals import Context

from .gana_045 import GanaProfile, gana_profile, resolve, derive_gana, selected_rule
from .lexical_044 import qualify_lexeme, reviewed_themes, REVIEWED_FUTURES

P='Parasmaipada'; A='Atmanepada'; U=(P,A)
# Each regular thematic profile stores a base BEFORE thematic a, not words.
# The root, source ID, admitted pada and stem are independently reviewed.
THEMES={
 '01.0003':('spardh','spardh',(A,)), '01.0005':('bādh','bādh',(A,)),
 '01.0016':('mud','mod',(A,)), '01.0463':('jap','jap',(P,)),
 '01.0640':('car','car',(P,)), '01.0746':('rakṣ','rakṣ',(P,)),
 '01.0822':('has','has',(P,)), '01.0979':('pat','pat',(P,)),
 '01.1136':('nam','nam',(P,)), '01.1140':('tap','tap',(P,)),
 '01.1151':('pac','pac',U), '01.1157':('yaj','yaj',U),
 '01.1159':('vah','vah',U), '04.0001':('div','dīvy',(P,)),
 '04.0068':('budh','budhy',(A,)), '04.0073':('man','many',(A,)),
 '04.0091':('naś','naśy',(P,)), '04.0146':('kup','kupy',(P,)),
 '06.0001':('tud','tud',U), '06.0005':('kṣip','kṣip',U),
 '06.0160':('viś','viś',(P,)), '10.0001':('cur','coray',U),
 '01.1049':('nī','nay',U), '01.0642':('ji','jay',(P,)),
}
THEMES.update(reviewed_themes())
# Non-thematic stem functions are class-specific and use shared tiṅ endings.
ATHEMATIC={
 '02.0060':('as','as',(P,)), '02.0002':('han','han',(P,)), '03.0001':('hu','hu',(P,)),
 '03.0010':('dā','dā',U), '05.0001':('su','su',U),
 '07.0007':('yuj','yuj',U), '07.0001':('rudh','rudh',U),
 '08.0001':('tan','tan',U), '08.0010':('kṛ','kṛ',U),
 '09.0001':('krī','krī',U),
}
# Explicit irregular strong/weak junction evidence. Only third singular is
# qualified for these profiles; other cells require independent allomorphs.
ISOLATED_ATHEMATIC={
 '02.0001':('ad','at','ti',None,None),
 '02.0044':('yā','yā','ti','yā','t'),
 '02.0046':('bhā','bhā','ti','bhā','t'),
 '03.0006':('bhṛ','bibhar','ti',None,None),
 '03.0009':('hā','jahā','ti',None,None),
 '03.0011':('dhā','dadhā','ti','dadhā','t'),
 '05.0005':('ci','cino','ti','cino','t'),
 '05.0016':('āp','āpno','ti','āpno','t'),
 '05.0017':('śak','śakno','ti','śakno','t'),
 '07.0002':('bhid','bhinat','ti','bhinat',''),
 '07.0003':('chid','chinat','ti','cchinat',''),
 '07.0015':('piṣ','pinaṣ','ṭi',None,None),
 '08.0009':('man','manu','te','manu','ta'),
 '09.0014':('pū','punā','ti','punā','t'),
 '09.0016':('lū','lunā','ti','lunā','t'),
 '09.0043':('jñā','jānā','ti','jānā','t'),
 '09.0044':('bandh','badhnā','ti','badhnā','t'),
 '09.0071':('grah','gṛhṇā','ti','gṛhṇā','t'),
}
# Restrict each athematic profile to the reviewed pada.
for _code,(_label,*_) in ISOLATED_ATHEMATIC.items():
    _pada=A if _code=='08.0009' else P
    _e=qualify_lexeme(_code)
    if _e.canonical_root!=_label or _pada not in _e.source_padas:
        raise ValueError('athematic source identity mismatch: '+_code)
    ATHEMATIC[_code]=(_label,_label,(_pada,))
# Simple future base + iṭ + s/ṣ + y; periphrastic oblique agent-base
# ending in t/dh/ṭ etc. iṭ for each environment is independent.
@dataclass(frozen=True)
class Future:
    base: str
    it: bool
    s: str
    agent: str|None
    agent_it: bool|None
    padas: tuple[str,...]
    agent_alternative: str|None=None
FUTURE={
 '01.0001':Future('bhav',True,'ṣ','bhavit',True,(P,)),
 '01.0381':Future('paṭh',True,'ṣ','paṭhit',True,(P,)),
 '01.1164':Future('vad',True,'ṣ','vadit',True,(P,)),
 '01.1137':Future('gam',True,'ṣ','gant',False,(P,)),
 '01.1049':Future('ne',False,'ṣ','net',False,U),
 '01.0642':Future('je',False,'ṣ','jet',False,(P,)),
 '01.1074':Future('pā',False,'s','pāt',False,(P,)),
 '01.1077':Future('sthā',False,'s','sthāt',False,(P,)),
 '01.1143':Future('drak',False,'ṣ','draṣṭ',False,(P,)),
 '01.0011':Future('vand',True,'ṣ','vandit',True,(A,)),
 '01.0574':Future('sev',True,'ṣ','sevit',True,(A,)),
 '01.0002':Future('edh',True,'ṣ','edhit',True,(A,)),
 '01.1130':Future('lap',False,'s','labdh',False,(A,)),
 '01.1151':Future('pak',False,'ṣ','pakt',False,U),
 '01.1157':Future('yak',False,'ṣ','yaṣṭ',False,U),
 '01.1159':Future('vak',False,'ṣ','voḍh',False,U),
 '03.0010':Future('dā',False,'s','dāt',False,U),
 '05.0001':Future('so',False,'ṣ','sot',False,U),
 '08.0010':Future('kar',True,'ṣ','kart',False,U),
 '09.0001':Future('kre',False,'ṣ','kret',False,U),
 '10.0001':Future('coray',True,'ṣ','corayit',True,U),
 '02.0002':Future('han',True,'ṣ','hant',False,(P,)),
 '04.0001':Future('dev',True,'ṣ','devit',True,(P,)),
 '06.0001':Future('tot',False,'s','tott',False,U),
 '07.0007':Future('yok',False,'ṣ','yokt',False,U),
 '04.0073':Future('maṃ',False,'s','mant',False,(A,)),
 '06.0078':Future('eṣ',True,'ṣ','eṣit',True,(P,),'eṣṭ'),
}
for _code,(_base,_it,_s,_agent,_agent_it) in REVIEWED_FUTURES.items():
    FUTURE[_code]=Future(_base,_it,_s,_agent,_agent_it,THEMES[_code][2])
# Explicitly attested/lexically qualified perfect allomorphs. Ending arrays
# represent shared morphology; exceptions retain stem selection, not surfaces.
PERFECT={
 '01.0001':('babhūv','babhūv','babhūv','babhūv', (P,), 'it'),
 '02.0060':('ās','ās','ās','ās',(P,), 'it'),
 '08.0010':('cakār','cakar','cakr','cakṛ',U,'noit'),
 '01.1137':('jagām','jagam','jagm','jagm',(P,),'it'),
 '02.0002':('jaghān','jaghan','jaghn','jaghn',(P,),'it'),
 '05.0001':('suṣāv','suṣav','suṣuv','suṣuv',U,'it'),
 '08.0001':('tatān','tan','ten','ten',U,'it'),
}
# Agent / impersonal passive stem before a; only explicit licenses.
PASSIVE={'01.0001':('bhū','bhūy',False,True),
 '01.0381':('paṭh','paṭhy',True,False), '01.1137':('gam','gamy',False,True),
 '08.0010':('kṛ','kriy',True,False),'03.0010':('dā','dīy',True,False),
 '01.1151':('pac','pacy',True,False),'01.1049':('nī','nīy',True,False),
 '01.1143':('dṛś','dṛśy',True,False),'01.1157':('yaj','ijy',True,False),
 '01.1159':('vah','uhy',True,False),'02.0002':('han','hany',True,False),'10.0001':('cur','cory',True,False),'06.0001':('tud','tudy',True,False),'01.1077':('sthā','sthīy',False,True)}
# Isolated source-qualified perfect cells for otherwise unimplemented
# strong/weak paradigms; expand only with independently checked morphology.
PERFECT_ISOLATED={'04.0001':('didev','a'),'06.0001':('tutod','a'),
                  '07.0007':('yuyoj','a'),'09.0001':('cikrāy','a'),
                  '06.0078':('iyeṣ','a')}
AORIST_CODES=frozenset(('01.0001','03.0010','01.1137','08.0010','01.1074','01.1077',
                        '02.0002','04.0001','05.0001','06.0001','07.0007','09.0001','10.0001','06.0078'))
LABELS={**ACTIVE,**MIDDLE,**{c:v[0] for c,v in THEMATIC.items()},
        **{c:v[0] for c,v in THEMES.items()},**{c:v[0] for c,v in ATHEMATIC.items()}}
KNOWN=frozenset(LABELS)
CORE=('Lat','Lan','Lit','Lun','Lrt','Lut')

@dataclass(frozen=True)
class RootQualification:
    code: str
    gana: str
    upadesa: str
    upadesa_accent_marks: tuple[tuple[int,str],...]
    nasal_marks: tuple[int,...]
    native_padas: tuple[str,...]
    simple_future_it: str
    periphrastic_future_it: str
    status: str
    evidence: object=None
    profile: GanaProfile|None=None

def qualify_root(code):
    e=root(code);u=e.upadesa
    accents=tuple((i,'anudatta' if c=='\\' else 'svarita') for i,c in enumerate(u) if c in '\\^')
    nasal=tuple(i for i,c in enumerate(u) if c=='~')
    p=THEMES.get(code) or ATHEMATIC.get(code)
    padas=p[2] if p else (A,) if code in MIDDLE else (P,) if code in LABELS else ()
    profile=gana_profile(code)
    padas=tuple(dict.fromkeys(padas+profile.padas()))
    f=FUTURE.get(code)
    def inferred(la):
        values={pat.name=='it' for (v,l),(pat,_) in profile.licenses.items() if v!='k' and l==la}
        return values.pop() if len(values)==1 else None
    def it(x):return 'seṭ' if x is True else 'aniṭ' if x is False else 'unknown'
    return RootQualification(code,e.gana,u,accents,nasal,padas,it(f.it if f else inferred("Lrt")),'veṭ' if f and f.agent_alternative else it(f.agent_it if f else inferred("Lut")),
                             'qualified' if padas else 'passive-only' if profile.licenses else 'unqualified',qualify_lexeme(code),profile)

@dataclass(frozen=True)
class TemporalContext:
    time: str # present, past, future
    outside_today: bool|None=None
    witnessed: bool|None=None
    general_intent: bool=False
    unrealized_conditional: bool=False

@dataclass(frozen=True)
class TemporalRequest:
    root: RootRef
    context: TemporalContext
    person: str
    number: str
    pada: str|None=None
    prayoga: str='Kartari'
    it_variant: bool|None=None

@dataclass(frozen=True)
class TenseDecision:
    status: str
    lakara: str|None
    rule: str|None
    reason: str=''

def select_tense(c):
    if not isinstance(c,TemporalContext) or c.time not in ('past','present','future'):
        return TenseDecision('invalid',None,None,'explicit temporal relation required')
    if any(x is not None and type(x) is not bool for x in (c.outside_today,c.witnessed)) or type(c.general_intent) is not bool or type(c.unrealized_conditional) is not bool:
        return TenseDecision('invalid',None,None,'explicit boolean or unknown required')
    if c.unrealized_conditional:
        if c.time=='present':return TenseDecision('pending',None,None,'present conditional not licensed here')
        return TenseDecision('selected','Lrn','3.3.140' if c.time=='past' else '3.3.139')
    if c.time=='present':return TenseDecision('selected','Lat','3.2.123')
    if c.general_intent or c.outside_today is False:
        return TenseDecision('selected','Lun' if c.time=='past' else 'Lrt','3.2.110' if c.time=='past' else '3.3.13')
    if c.outside_today is None:return TenseDecision('pending',None,None,'today/non-today scope or general temporal intention unknown')
    if c.time=='future':return TenseDecision('selected','Lut','3.3.15')
    if c.witnessed is None:return TenseDecision('pending',None,None,'direct apprehension unknown')
    return TenseDecision('selected','Lan' if c.witnessed else 'Lit','3.2.111' if c.witnessed else '3.2.115')

# Cell order third singular to first plural.
PPRIMARY=('ti','taḥ','anti','si','thaḥ','tha','mi','vaḥ','maḥ')
PSECOND=('t','tām','an','ḥ','tam','ta','am','va','ma')
MPRIMARY=('te','āte','ate','se','āthe','dhve','e','vahe','mahe')
MSECOND=('ta','ātām','ata','thāḥ','āthām','dhvam','i','vahi','mahi')
PASSPATTERN=('ta','ātām','ata','thāḥ','āthām','dhvam','i','vahi','mahi')
GANA_RULE={1:'3.1.68',2:'2.4.72',3:'2.4.75',4:'3.1.69',5:'3.1.73',6:'3.1.77',7:'3.1.78',8:'3.1.79',9:'3.1.81',10:'3.1.25'}

def augment(r,out):
    """Distinguish technical āṭ from an ordinary ā vowel at a junction."""
    out=tuple(out)
    if out[0] not in VOWELS:
        new=('a',)+out;r.note('at-augment','6.4.71',(out,),(new,));return new
    r.note('aat-augment','6.4.72',(out,),(('ā',),out))
    s=State(('ā',),right=out,affix=AffixSlot('आट्'))
    ev=candidates(s,('6.1.90',),evidence=r.evidence,tag={'samhita'})
    if len(ev)!=1 or ev[0].action!='boundary_rewrite':raise Unsupported('āṭ-vṛddhi unresolved')
    new=ev[0].segments
    r.note('aat-vrddhi','6.1.90',(('ā',),out),(new,));return new

def athematic(label,la,pada,i):
    """Compute qualified stem allomorph and ending, not a surface paradigm."""
    past=la=='Lan';mid=pada==A
    end=(MSECOND if past else MPRIMARY)[i] if mid else (PSECOND if past else PPRIMARY)[i]
    strong=not mid and i in (0,3,6)
    vowel=end[0] in 'aāie'
    if label=='as':
        if mid:raise Unsupported('as middle not licensed')
        if past:
            return 'as',('īt','tām','an','īḥ','tam','ta','am','va','ma')[i]
        return ('a','si') if i==3 else (('as' if strong else 's'),end)
    if label=='han':
        if mid:raise Unsupported('han middle not qualified')
        if i==0:return ('han','') if past else ('han','ti')
        if i==2:return 'ghn',end
        if i==3:return ('han','') if past else ('haṃ','si')
        if i==6:return 'han',end
        if i in (1,4,5):return 'ha',end
        return 'han',end
    if label in ('hu','su','tan','kṛ'):
        base={'hu':'juh','su':'sun','tan':'tan','kṛ':'kur'}[label]
        strongstem='kar' if label=='kṛ' else base
        if strong:
            if past and i==6:return strongstem+'av','am'
            if not past and i==3:return strongstem+'o','ṣi'
            return strongstem+'o',end
        if label=='hu' and i==2:
            return ('juhav','uḥ') if past else ('juhv','ati')
        if vowel:return base+'v',end
        if label=='kṛ' and i in (7,8):return ('kur' if i==8 else 'kur'),end
        if mid and not past and i==3:return base+'u','ṣe'
        return base+'u',end
    if label=='krī':
        stem='krīṇ'+('ā' if strong else '' if vowel else 'ī')
        if mid and not past and i==3:end='ṣe'
        if not mid and past and i==6:end='m'
        return stem,end
    if label=='dā':
        # class 3 weak dad / dat; strong dadā; attested sandhi.
        if strong:return 'dadā',('m' if past and i==6 else end)
        if mid:
            if i==0:return 'dat',('ta' if past else 'te')
            if i==5:return 'dad',('dhvam' if past else 'dhve')
            if i==3:return 'dat',('thāḥ' if past else 'se')
        if not mid and i==2:return ('dad','uḥ') if past else ('dad','ati')
        if not mid and i in (1,4,5):return 'dat',end
        return 'dad',end
    if label in ('yuj','rudh'):
        s='yunaj' if label=='yuj' else 'ruṇadh'
        w='yuñj' if label=='yuj' else 'rundh'
        if strong:
            if i==6:return s,end
            if past:return ('yunak' if label=='yuj' else 'ruṇat'),''
            return ('yunak','ti' if i==0 else 'ṣi') if label=='yuj' else ('ruṇad','dhi') if i==0 else ('ruṇat','si')
        if vowel or end[0] in 'vm':return w,end
        if label=='yuj':
            if end.startswith('dh'):return 'yuṅg',end
            return 'yuṅk',('ṣe' if end=='se' else end)
        if end.startswith('s'):return 'runt',end
        if end.startswith('dh'):return 'rund',end
        if end.startswith(('t','th')):return 'rund','dh'+end[2:] if end.startswith('th') else 'dh'+end[1:]
    raise Unsupported('athematic stem junction not qualified')

def perfect(code,pada,i):
    if code in PERFECT_ISOLATED:
        if pada==P and i==0:return PERFECT_ISOLATED[code]
        if code=='09.0001' and pada==P and i in (1,2,6,7,8):
            return ('cikrāy','a') if i==6 else ('cikriy',('','atuḥ','uḥ','','','','','iva','ima')[i])
        raise Unsupported('perfect allomorph not qualified for this cell')
    if code=='10.0001':
        a,b=perfect('02.0060' if pada==P else '08.0010',pada,i)
        return ('corayām' if pada==P else 'corayāñ')+a,b
    if code=='03.0010':
        if pada==P:
            if i in (0,6):return 'dad','au'
            if i==3:return 'dadā','tha'
            return 'dad',('a','atuḥ','uḥ','itha','athuḥ','a','a','iva','ima')[i]
        return 'dad',('e','āte','ire','iṣe','āthe','idhve','e','ivahe','imahe')[i]
    strong,second,weak,ivowel,padas,it=PERFECT[code]
    if pada not in padas:raise Unsupported('perfect pada not qualified')
    if pada==A:
        end=('e','āte','ire','ṣe','āthe','dhve','e','vahe','mahe')[i]
        if code=='08.0010':return (ivowel if i in (3,5,7,8) else weak),('ḍhve' if i==5 else end)
        return weak,('e','āte','ire','iṣe','āthe','idhve','e','ivahe','imahe')[i]
    if i in (0,6):return strong,'a'
    if i==3:
        if code=='08.0001':return weak,'itha'
        return second,'itha' if it=='it' else 'tha'
    if i in (7,8):return ivowel,('i' if it=='it' else '')+('va' if i==7 else 'ma')
    return weak,('a','atuḥ','uḥ','tha','athuḥ','a','a','va','ma')[i]

def aorist(code,pada,i):
    if code in ('02.0002','04.0001','05.0001'):
        if code=='05.0001' and pada==A and i==0:return 'soṣ','ṭa','3.1.44'
        if pada!=P:raise Unsupported('aorist pada not qualified')
        return {'02.0002':'vadh','04.0001':'dev','05.0001':'sāv'}[code],('īt','iṣṭām','iṣuḥ','īḥ','iṣṭam','iṣṭa','iṣam','iṣva','iṣma')[i], '2.4.43' if code=='02.0002' else '3.1.44'
    if code in ('06.0001','07.0007','06.0078'):
        if i==0 and pada==P:return {'06.0001':'tauts','07.0007':'yaukṣ','06.0078':'iṣ'}[code],'īt','3.1.44'
        if i==0 and pada==A and code=='07.0007':return 'yuk','ta','3.1.44'
        raise Unsupported('aorist allomorph not qualified for this cell')
    if code=='09.0001' and pada==P:return 'kraiṣ',('īt','ṭām','uḥ','īḥ','ṭam','ṭa','am','va','ma')[i],'3.1.44'
    if code=='10.0001' and pada==P:return 'cūcur',ACT['Lan'][i],'3.1.48'
    if code=='08.0010':
        if pada==P:return 'kārṣ',('īt','ṭām','uḥ','īḥ','ṭam','ṭa','am','va','ma')[i],'3.1.44'
        if pada==A:
            return 'kṛ',('ta','ṣātām','ṣata','thāḥ','ṣāthām','ḍhvam','ṣi','ṣvahi','ṣmahi')[i],'3.1.44'
    if pada!=P:raise Unsupported('root/a-aorist active only')
    if code=='01.0001':
        return 'bhū'+('v' if i in (2,6) else ''),PSECOND[i],'2.4.77'
    if code in ('03.0010','01.1074','01.1077'):
        base={'03.0010':'d','01.1074':'p','01.1077':'sth'}[code]
        return base+('' if i==2 else 'ā'),('t','tām','uḥ','ḥ','tam','ta','m','va','ma')[i],'2.4.77'
    if code=='01.1137':return 'gam',ACT['Lan'][i],'3.1.55'
    raise Unsupported('aorist subtype not established')

def _commit(h,r,rule,new,phase):
    before=h.surface()
    # Reassert invariant lexical features on the new owner image and record
    # the actual completed grammatical phase. No stale coordinate facts.
    new=replace(new,facts=frozenset(x for x in new.facts if not x.startswith('phase:'))|{'phase:'+phase})
    patch=h.commit(Reader(rule),new,reads=('base','affix','right','grammar'))
    if patch:r.history.append(patch)
    r.note(phase,rule,(before.base,before.affix),(new.base,new.affix))

def derive_tense(q,decision=None,*,it_variant=None):
    if not isinstance(q,LexicalTinanta):return pending('typed finite request required')
    try:compile_request(q)
    except (ValueError,TypeError,KeyError) as exc:return pending(str(exc))
    code=q.root.code
    profile=gana_profile(code)
    if it_variant is not None and (type(it_variant) is not bool or q.lakara!='Lut' or
        code not in FUTURE or not FUTURE[code].agent_alternative):
        return pending('iṭ variant not qualified for this affix context')
    if q.pada is None and q.prayoga=='Kartari' and profile.declared=='pa':
        return pending('pada selection requires an explicit semantic choice')
    if code=='06.0078' and q.lakara=='Lut' and q.prayoga=='Kartari' and it_variant is None:
        return pending('veṭ: specify iṭ or no-iṭ periphrastic variant')
    match=resolve(q,profile)
    if q.chandasi and not match and it_variant is None:
        from .rigveda_047 import choose, realize
        choice=choose(q)
        if choice:
            return realize(q,choice)
        if q.svaras:
            return pending('no unique accented reading, specify a verse with derive_at_verse')
    # Retain the previous hand-reviewed paths where established, including
    # the āsa perfect, historical replay and explicit iṭ alternative.
    if code in KNOWN and (not match or (q.prayoga=='Kartari' and q.lakara!='Lot')
                         or (q.prayoga!='Kartari' and code in PASSIVE and q.lakara in ACT)):
        old=_reviewed_tense(q,decision,it_variant=it_variant)
        if old.completed or not match:return old
    if match:
        return derive_gana(q,profile,match,decision)
    if profile.supplemental:return pending('supplemental cell lacks an unambiguous class witness')
    return pending('no qualified gaṇa operation for this context')

def _reviewed_tense(q,decision=None,*,it_variant=None):
    if not isinstance(q,LexicalTinanta):return pending('typed finite request required')
    try:compile_request(q)
    except (ValueError,TypeError,KeyError) as e:return pending(str(e))
    code=q.root.code;label=LABELS.get(code)
    # The existing independently documented Vedic joṣiṣat witness (X0003)
    # is an active exception to the classical lexical middle pada of juṣ.
    # Admit only the exact cell and no guessed register/accent alternatives.
    if (code=='06.0008' and q.lakara=='Let' and q.chandasi and
        q.pada==P and q.prayoga=='Kartari' and q.person=='Prathama' and q.number=='Eka' and
        not (q.root.prefixes or q.root.sanadi or q.root.gatis or q.root.artha or q.svaras or q.skip_at_agama or q.let_stem)):
        from .advanced_041 import derive as prior
        return prior(LakaraRequest('juṣ','leṭ','prathama','singular','X0003: attested Vedic active exception; identity 06.0008',pada='parasmaipada',register='vedic'))

    if not label:
        evidence=qualify_lexeme(code)
        return pending('native lexical profile not implemented for '+code+'; '+evidence.source_kind)
    if q.root.prefixes or q.root.sanadi or q.root.gatis or q.root.artha or root(code).prescribed_prefixes or q.chandasi or q.svaras or q.skip_at_agama or q.let_stem:
        return legacy(q)
    if q.pada is None:
        allowed=(A,) if q.prayoga!='Kartari' else qualify_root(code).native_padas
        if len(allowed)!=1:return pending('pada unresolved; specify or establish semantic qualification')
        q=replace(q,pada=allowed[0])
    i=PE.index(q.person)*3+NU.index(q.number);la=q.lakara;pada=q.pada
    if it_variant is not None and (type(it_variant) is not bool or la!='Lut' or code not in FUTURE or not FUTURE[code].agent_alternative):return pending('iṭ variant not qualified for this affix context')
    reviewed=THEMES.get(code) or ATHEMATIC.get(code)
    licensed=reviewed[2] if reviewed else (A,) if code in MIDDLE else (P,)
    if q.prayoga=='Kartari' and pada not in licensed:return pending('reviewed pada not qualified for identity')
    # Older paths remain authoritative outside the added patterns.
    added=(q.prayoga!='Kartari' or la in ('Lrt','Lrn','Lut') and code in FUTURE or la=='Lit' and (code in PERFECT or code in PERFECT_ISOLATED or code in ('03.0010','10.0001'))
           or la=='Lun' and code in AORIST_CODES or la in ACT and code in THEMES
           or la in ('Lat','Lan') and code in ATHEMATIC)
    if not added:return legacy(q)
    r=Runner('kala-lakara', 'pinned identity '+code+'; qualified tense-stem morphology')
    try:
        s=State(parse(label));h=StateHistory(s)
        rq=LakaraRequest(label,LA_MAP[la],('prathama','madhyama','uttama')[PE.index(q.person)],('singular','dual','plural')[NU.index(q.number)],r.evidence,
                          pada='parasmaipada' if pada==P else 'atmanepada')
        if decision and decision.rule=='3.3.140':
            es=candidates(s,('3.3.140',),evidence=r.evidence,root=s.stem,time='past',tag={'lin_environment','noncompletion','verbal_root'})
            if len(es)!=1:raise Unsupported('past conditional license unresolved')
            lic=es[0]
        else:lic=license_lakara(rq,r,s)
        _commit(h,r,lic.rule,replace(s,affix=AffixSlot(lic.affix),facts=frozenset({'gana:'+root(code).gana,'pada:'+pada,'prayoga:'+q.prayoga,'lakara:'+la})),'lakara')
        s=h.surface()
        ti=candidates(s,('3.4.78',),evidence=r.evidence,voice='parasmaipada' if pada==P else 'atmanepada',
                      position=('third','second','first')[PE.index(q.person)],number=('singular','dual','plural')[NU.index(q.number)])
        if len(ti)!=1:raise Unsupported('tiṅ license unresolved')
        _commit(h,r,'3.4.78',replace(s,affix=AffixSlot(ti[0].affix)),'ting')
        past=la in ('Lan','Lun','Lrn')
        if q.prayoga!='Kartari':
            if code not in PASSIVE or la not in ('Lat','Lan','Lot','VidhiLin') or pada!=A:raise Unsupported('passive/impersonal tense not qualified')
            _,stem,karman,bhava=PASSIVE[code]
            if q.prayoga=='Karmani' and not karman:raise Unsupported('transitive passive not qualified')
            if q.prayoga=='Bhave' and (not bhava or i!=0):raise Unsupported('impersonal construction requires qualified root and third singular')
            if q.prayoga not in ('Karmani','Bhave'):raise Unsupported('unknown prayoga')
            rule='3.1.67';end=MID[la][i]
        elif la in ('Lrt','Lrn','Lut'):
            f=FUTURE[code]
            if pada not in f.padas:raise Unsupported('future pada not qualified')
            rule='3.1.33'
            if la=='Lut':
                if f.agent is None:raise Unsupported('periphrastic future agent not qualified')
                if f.agent_alternative and it_variant is None:raise Unsupported('veṭ: specify iṭ or no-iṭ periphrastic variant')
                stem=f.agent_alternative if it_variant is False else f.agent
                end=(('ā','ārau','āraḥ','āsi','āsthaḥ','āstha','āsmi','āsvaḥ','āsmaḥ') if pada==P else
                     ('ā','ārau','āraḥ','āse','āsāthe','ādhve','āhe','āsvahe','āsmahe'))[i]
                r.note('qualified-tasi-it-decision','3.1.33',(label,),(it_variant if f.agent_alternative else f.agent_it,));past=False
            else:
                stem=f.base+('i' if f.it else '')+f.s+'y';end=(ACT if pada==P else MID)['Lan' if past else 'Lat'][i]
                r.note('qualified-sya-it-decision','3.1.33',(label,),(f.it,))
        elif la=='Lit':
            stem,end=perfect(code,pada,i);rule='3.1.35' if code=='10.0001' else '6.1.8'
        elif la=='Lun':
            stem,end,rule=aorist(code,pada,i)
        elif code in THEMES:
            _,stem,_=THEMES[code];rule=GANA_RULE[int(code[:2])];end=(ACT if pada==P else MID)[la][i]
        else:
            if code in ISOLATED_ATHEMATIC:
                if i!=0:raise Unsupported('strong/weak allomorph not independently qualified for this cell')
                _,present,pe,past_stem,pa=ISOLATED_ATHEMATIC[code]
                stem,end=(past_stem,pa) if past else (present,pe)
                if stem is None:raise Unsupported('past allomorph not independently qualified')
            else:stem,end=athematic(label,la,pada,i)
            rule=GANA_RULE[int(code[:2])]
        # Lexically qualified stem and affix operations, not claims that every
        # individual phonological subrule was automatically selected.
        s=h.surface();_commit(h,r,rule,replace(s,base=parse(stem)),'qualified-stem')
        s=h.surface();ending=parse(end) if end else ()
        _commit(h,r,'3.4.78',replace(s,affix=AffixSlot(s.affix.name,ending)),'qualified-ending')
        out=h.surface().base+ending
        # Combine the owned channels before augmentation. The ending remains
        # separately represented in earlier snapshots.
        s=h.surface();_commit(h,r,'3.4.78',replace(s,base=out,affix=None),'surface-boundary')
        if past:
            new=augment(r,out);s=h.surface()
            if out[0] in VOWELS:
                _commit(h,r,'6.4.72',replace(s,base=('ā',),right=out,affix=AffixSlot('आट्',())),'aat-owned-boundary')
                s=h.surface();_commit(h,r,'6.1.90',replace(s,base=new,right=(),affix=None),'aat-merged')
            else:_commit(h,r,'6.4.71',replace(s,base=new),'augmented-surface')
            out=new
        return r.result('complete',render(out))
    except (ValueError,KeyError,TypeError) as exc:return r.result('unsupported',reason=str(exc))

def derive_temporal(q):
    d=select_tense(q.context)
    if d.status!='selected':return pending(d.reason)
    try:req=LexicalTinanta(q.root,d.lakara,q.person,q.number,q.pada,q.prayoga)
    except (TypeError,ValueError) as exc:return pending(str(exc))
    return derive_tense(req,d,it_variant=q.it_variant)

@dataclass(frozen=True)
class TensePlan:
    status: str
    request: LexicalTinanta|None
    gana: str|None
    candidate_stages: tuple[tuple[str,tuple[str,...]],...]
    missing: tuple[str,...]

def plan_tense(request):
    """Source-position structural plan, including unqualified roots.

    Lists candidate stages, not a proof that all guards, variants and
    historical dependencies have been resolved.
    """
    if isinstance(request,TemporalRequest):
        decision=select_tense(request.context)
        if decision.status!='selected':return TensePlan('pending',None,None,(),(decision.reason,))
        q=LexicalTinanta(request.root,decision.lakara,request.person,request.number,request.pada,request.prayoga)
    elif isinstance(request,LexicalTinanta):q=request;decision=None
    else:return TensePlan('invalid',None,None,(),('typed finite request required',))
    try:
        compile_request(q);e=root(q.root.code);qual=qualify_root(e.code)
    except (ValueError,TypeError,KeyError) as exc:return TensePlan('invalid',None,None,(),(str(exc),))
    g=int(e.code[:2]);la=q.lakara;missing=[]
    rule=decision.rule if decision else {
        'Lat':'3.2.123','Lan':'3.2.111','Lit':'3.2.115','Lun':'3.2.110','Lrt':'3.3.13','Lut':'3.3.15',
        'Lrn':'3.3.139','Lot':'3.3.162','VidhiLin':'3.3.161','AshirLin':'3.3.173','Let':'3.4.7'}[la]
    stages=[('lakara',(rule,)),('pada',('1.3.12','1.3.72','1.3.78')),('ting',('3.4.78',))]
    if q.prayoga!='Kartari':
        stages.append(('prayoga',('1.3.13','3.1.67')))
        if e.code not in PASSIVE or la not in ACT:missing.append('prayoga stem or tense not qualified')
    elif la in ACT:
        stages.append(('gana-vikarana',('3.1.68',GANA_RULE[g]) if g in (2,3) else ('3.1.25','3.1.68') if g==10 else (GANA_RULE[g],)))
    elif la in ('Lrt','Lrn','Lut'):
        stages.append(('future-vikarana',('3.1.33','7.2.35')))
        it=qual.periphrastic_future_it if la=='Lut' else qual.simple_future_it
        if it=='unknown':missing.append('affix-specific iṭ qualification absent')
        if it=='veṭ' and (not isinstance(request,TemporalRequest) or request.it_variant is None):missing.append('explicit veṭ branch needed')
    elif la=='Lit':stages.append(('perfect-stem',('3.1.35','3.1.40') if g==10 else ('6.1.8',)))
    elif la=='Lun':stages.append(('aorist-subtype',('3.1.43','3.1.44','3.1.45','3.1.48','3.1.55','2.4.77')))
    else:missing.append('additional mood stem not qualified by this planner')
    if la in ('Lan','Lun','Lrn'):stages.append(('augment',('6.4.71','6.4.72','6.1.90')))
    if qual.status=='unqualified':
        missing.append('lexical stem/pada profile absent')
        missing.extend(qual.evidence.blockers)
    if e.code in ISOLATED_ATHEMATIC and la in ('Lat','Lan'):
        profile=ISOLATED_ATHEMATIC[e.code]
        if q.person!='Prathama' or q.number!='Eka' or (la=='Lan' and profile[3] is None):
            missing.append('strong/weak allomorph not independently qualified for this cell')
    if e.code in ATHEMATIC and la in ('Lot','VidhiLin'):
        missing.append('athematic mood allomorph not qualified')

    if q.prayoga=='Kartari' and la=='Lit' and e.code not in {*PERFECT,*PERFECT_ISOLATED,'03.0010','10.0001'}:missing.append('perfect allomorph not qualified')
    if q.prayoga=='Kartari' and la=='Lun' and e.code not in AORIST_CODES:missing.append('aorist subtype not qualified')
    vedic=(e.code=='06.0008' and la=='Let' and q.chandasi and q.pada==P and q.person=='Prathama' and q.number=='Eka'
           and q.prayoga=='Kartari' and not(q.svaras or q.skip_at_agama or q.let_stem or q.root.prefixes or q.root.sanadi or q.root.gatis or q.root.artha))
    if vedic:
        missing=[m for m in missing if m!='additional mood stem not qualified by this planner']
        stages.append(('attested-vedic-exception',('3.1.34','7.2.35','3.4.94','3.4.97')))
    if q.prayoga=='Kartari' and q.pada is not None and q.pada not in qual.native_padas and not vedic:missing.append('requested pada not qualified')
    if q.pada is None and q.prayoga=='Kartari' and len(qual.native_padas)!=1:missing.append('pada selection unresolved')
    if q.root.prefixes or q.root.sanadi or e.prescribed_prefixes:missing.append('prefixed/derived morphology not qualified')
    profile=gana_profile(e.code)
    selection=resolve(q,profile)
    if q.chandasi and not selection:
        from .rigveda_047 import choose
        choice=choose(q)
        if choice:
            selection=choice[1]
            if q.svaras:
                stages.append(('vedic-accent',('6.1.158',)))
        elif q.svaras:
            missing.append('no unique accented reading')
    if selection:
        voice,pattern,_=selection
        missing=[]
        if q.lakara=='Lut' and q.prayoga=='Kartari' and e.code=='06.0078' and (not isinstance(request,TemporalRequest) or request.it_variant is None):
            missing.append('explicit veṭ branch needed')
        if la!='Let' and q.prayoga=='Kartari' and e.code in ('01.0991','06.0164','06.0139'):
            stages.append(('conditional-pada',('1.3.61' if e.code=='06.0139' else '1.3.60',)))
        if la=='Let':
            from .vedic_046 import rules
            rid,end=rules(profile,voice,pattern,PE.index(q.person)*3+NU.index(q.number))
            stages.append(('vedic-stem-and-ending',(rid,'3.4.94',end)))
        else:
            stages.append(('licensed-family',(selected_rule(profile.gana,la,voice,pattern.name),)))
    elif not vedic and (e.code not in KNOWN or la=='Let'):missing.append('no qualified gaṇa operation for this cell')
    if isinstance(request,TemporalRequest) and request.it_variant is not None and (
            type(request.it_variant) is not bool or la!='Lut' or e.code!='06.0078'):
        missing.append('iṭ variant not qualified for this affix context')
    stages.append(('ending-and-surface',('3.4.78','8.2.66','8.3.15')))
    return TensePlan('pending' if missing else 'planned',q,e.gana,tuple(stages),tuple(missing))
