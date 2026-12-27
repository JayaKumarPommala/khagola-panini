"""Finite Vedic readings. Select a stem and an ending before applying padapāṭha signs."""
import csv
from collections import defaultdict
from dataclasses import dataclass, replace
from functools import lru_cache
from importlib.resources import files
from types import MappingProxyType
from .gana_045 import (P, A, PATTERNS, Pattern, PRESENT, gana_profile, stem, sounds,
                       resolve, derive_gana)
from .grammar_042 import LexicalTinanta, compile_request
from .lexical_native_042 import PE, NU, pending
from .vedic_046 import principal, endings
from .phonology import VOWELS, render

# Vedic stem proposals. These are NEVER sufficient by themselves to issue
# a form. The offline join checks lemma, inflection and two padapāṭhas.
THEMES = {
    '01.2008':('Bay','a'), '01.2013':('Say','a'),
    '01.2025':('mar','pa'), '01.2245':('proT','pa'), '01.2259':('cod','a'),
    '01.2268':('kzod','pa'), '01.2282':('tand','a'), '01.2292':('sAD','pa'),
    '01.2294':('seD','p'), '01.2295':('sparD','a'), '01.2317':('sap','pa'),
    '01.2351':('daB','p'), '01.2359':('reB','p'),
    '01.2430':('toS','a'), '01.2438':('arz','p'), '01.2450':('myakz','p'),
    '01.2490':('raMh','a'), '04.2005':('rIy','pa'), '04.2035':('tany','p'),
    '04.2062':('dfhy','a'), '06.2002':('yuv','pa'),
    '06.2017':('majj','p'), '06.2035':('Kud','p'), '06.2043':('kfp','a'),
    '06.2061':('inv','p'), '06.2068':('ucC','p'),
}
NASALS = {'05.2006':('un','p','Nuv'),
          '05.2030':('pruzR','pa','Nuuv'), '09.2012':('jun','p','Na'),
          '09.2024':('SraTn','a','Na')}
# Strong 3sg and 2sg junctions and the reduplicated present of vac.
ROOTS = {'02.2005':('kze','ti zi'), '02.2032':('tak','ti -'),
         '02.2043':('dAz','wi -'), '02.2049':('re','Qi -'),
         '03.2016':('vivak','ti - mi'), '03.2019':('mamat','- si'),
         '03.2022':('vavak','- zi')}
EXTRA = {('06.0008','Lun'):'joziz', ('03.0010','Lun'):'d',
         ('03.0011','Lun'):'D', ('01.1031','Lun'):'yaMs',
         ('04.0073','Lun'):'man', ('01.0869','Lit'):'papraT',
         ('03.0005','Lun'):'parz', ('02.0038','Lat'):'stav',
         ('05.0020','Lat'):'aSnav', ('08.0008','Lat'):'vanav',
         ('08.0010','Lat'):'kfRav'}


def present(code, v, la, i):
    from .families_049 import JUNCTIONS
    pair = JUNCTIONS.get(code,{}).get((v,la,i))
    if pair:
        part,end = pair
        return Pattern('RV junction',(end,)*9,'000000000'),('!'+part,)
    from .vedic_048 import present as additional
    result = additional(code,v,la,i)
    if result:
        return result
    if code in THEMES:
        part, voices = THEMES[code]
        if v in voices:
            return PATTERNS[la,v,'T'], ('!'+part,)
    elif code in NASALS:
        part, voices, family = NASALS[code]
        if v in voices and la != 'VidhiLin':
            return PATTERNS[la,v,family], ('!'+part,)
    elif code in ROOTS and v == 'p' and la == 'Lat' and i in (0,3,6):
        part, pair = ROOTS[code]
        end = (pair.split()+['-'])[i//3]
        if end != '-':
            return Pattern('Vedic junction',(end,)*9,'000000000'), ('!'+part,)


def let_pattern(p, v, system, i, part, long, choice, label):
    ends = tuple(endings(p,v,system,long,j)[choice if j == i else 0] for j in range(9))
    return Pattern(system+' '+label, ends, '000000000'), ('!'+part,)


# MW's reduplicated cit and juṣ forms are Vedic perfect subjunctives.
# Restrict the alias to that system and the documented voice.
PERFECT_ALIASES = {'03.2018':'01.0039','03.2023':'06.0008'}


def system_bases(p,v,system):
    bases = {}
    from .vedic_051 import SUBJ as new
    if (p.code,v,system) in new:
        bases['vedic51'] = new[p.code,v,system]
    from .vedic_050 import SUBJ
    if (p.code,v,system) in SUBJ:
        bases['vedic50'] = SUBJ[p.code,v,system]
    from .vedic_048 import SUBJUNCTIVE
    if system=='Lat' and p.code in SUBJUNCTIVE and v=='p':
        bases['alternate'] = (SUBJUNCTIVE[p.code][1],False)
    regular = principal(p,v,system)
    if regular:
        bases['shared'] = regular
    if system == 'Lat':
        result = present(p.code,v,'Lat',0)
        if result and result[0].name == 'T':
            bases['theme'] = (result[1][0][1:],True)
        elif p.code in NASALS and v in NASALS[p.code][1]:
            base, _, family = NASALS[p.code]
            bases['nasal'] = (base if family=='Na' else base+'av',family=='Na')
    if (p.code,system) in EXTRA:
        bases['special'] = (EXTRA[p.code,system],p.code in ('03.0010','03.0011'))
    if p.code in PERFECT_ALIASES and system=='Lit' and v=='p':
        bases['shared'] = principal(gana_profile(PERFECT_ALIASES[p.code]),v,system)
    return bases


def candidates(q, system):

    """Yield named derivation choices. Never match a surface string at runtime."""
    p = gana_profile(q.root.code)
    v = 'p' if q.pada == P else 'a'
    i = PE.index(q.person)*3 + NU.index(q.number)
    if q.lakara != 'Let':
        match = resolve(replace(q, chandasi=p.code=='02.2018', svaras=False),p)
        if match:
            yield 'ordinary', match
        from .vedic_051 import JOINS as new
        pair = new.get((p.code,v,q.lakara,i))
        if pair:
            part,end = pair
            yield 'junction51',(v,Pattern('RV junction',(end,)*9,'000000000'),('!'+part,))
        from .vedic_050 import JOINS
        pair = JOINS.get((p.code,v,q.lakara,i))
        if pair:
            part,end = pair
            name = 'RV augmentless' if q.lakara=='Lan' and p.code in ('09.2036','10.2097') else 'RV junction'
            yield 'junction50',(v,Pattern(name,(end,)*9,'000000000'),('!'+part,))
        if q.lakara in PRESENT:
            result = present(p.code,v,q.lakara,i)
            if result:
                yield 'vedic', (v,*result)
        return
    bases = system_bases(p,v,system)
    for key,(base,long) in bases.items():
        for choice,_ in enumerate(endings(p,v,system,long,i)):
            yield key+str(choice), (v,*let_pattern(p,v,system,i,base,long,choice,'RV'))


@dataclass(frozen=True, order=True)
class Reading:
    verse: str
    system: str
    branch: str
    marks: str
    token: str


@lru_cache(maxsize=4)
def index(*, legacy=False, run48=False, run49=False, run50=False):
    groups = defaultdict(list)
    paths = ['rigveda_047.tsv']
    if not legacy:
        paths.append('rigveda_048.tsv')
        if not run48:
            paths.append('rigveda_049.tsv')
            if not run49:
                paths.append('rigveda_050.tsv')
                if not run50:
                    paths.append('rigveda_051.tsv')
    for name in paths:
        with files('sanskrit_engine').joinpath('data',name).open(encoding='utf8') as stream:
            for c,v,la,i,system,key,marks,verse,token in csv.reader(stream,delimiter='\t'):
                groups[c,v,la,int(i)].append(Reading(verse,system,key,marks,token))
    return MappingProxyType({k:tuple(sorted(rows)) for k,rows in groups.items()})


def vedic_readings(q):
    if not isinstance(q,LexicalTinanta):
        return ()
    try:
        compile_request(q)
    except (TypeError,ValueError,KeyError):
        return ()
    if (not q.chandasi or q.prayoga!='Kartari' or q.pada not in (P,A) or
            q.skip_at_agama or q.root.prefixes or q.root.sanadi or q.root.gatis or q.root.artha):
        return ()
    i = PE.index(q.person)*3+NU.index(q.number)
    if q.root.code in PERFECT_ALIASES:
        if q.lakara!='Let' or q.let_stem not in (None,'Lit') or q.pada!=P:
            return ()
        rows = index().get((PERFECT_ALIASES[q.root.code],'p','Let',i),())
        return tuple(r for r in rows if r.system=='Lit' and r.branch.startswith('shared'))
    rows = index().get((q.root.code,'p' if q.pada==P else 'a',q.lakara,i),())
    return tuple(r for r in rows if not q.let_stem or q.let_stem==r.system)


def choose(q, verse=None, token=None):
    rows = vedic_readings(q)
    if verse is not None:
        rows = [r for r in rows if r.verse==verse]
    if token is not None:
        rows = [r for r in rows if r.token==token]
    if len({(r.system,r.branch,r.marks if q.svaras else '') for r in rows}) != 1:
        return None
    row = rows[0]
    return row,dict(candidates(q,row.system))[row.branch]


def accented(d, marks, source, rule='6.1.158'):
    from .history_041 import image, Patch
    from .history_040 import Reader
    from .derivation_coordinator import State
    from .prakriya_040 import AppliedStep
    from .phonology import parse
    names = {'U':'udatta','S':'svarita','N':'pracaya','L':'anudatta'}
    signs = {'U':'','S':'॑','N':'','L':'॒'}
    seq = parse(d.output)
    positions = [i for i,x in enumerate(seq) if x in VOWELS]
    if len(positions)!=len(marks):
        raise ValueError('accent and vowel counts differ')
    text = render(seq,'devanagari')
    for i,m in reversed(tuple(zip(positions,marks))):
        j = len(render(seq[:i+1],'devanagari'))
        # A final visarga belongs to the same written syllable as its vowel.
        if text[j:j+1]=='ः':
            j += 1
        text = text[:j]+signs[m]+text[j:]
    state = State(seq)
    toned = replace(state,tones=tuple(enumerate(names[m] for m in marks)))
    before,after = image(state,'base'),image(toned,'base')
    patch = Patch(Reader(rule,source),(('base',before),),(('base',before,after),))
    phase = 'vedic-accent'
    step = AppliedStep(phase,rule,(),toned.tones,(rule,),source)
    plan = replace(d.plan,phases=d.plan.phases+((phase,(rule,)),))
    return replace(d,plan=plan,output=text,steps=d.steps+(step,),history=d.history+(patch,))


def realize(q, choice):
    row,selection = choice
    source = 'RV '+row.verse+' DCS '+row.token
    d = derive_gana(q,gana_profile(q.root.code),selection,citation=source)
    if q.svaras:
        return accented(d,row.marks,source)
    return d


def derive_at_verse(q, verse, *, token=None):
    """Choose an attested morpheme path and padapāṭha accent by RV stanza."""
    if not isinstance(verse,str) or not verse:
        return pending('Ṛgveda stanza required')
    choice = choose(q,verse,token)
    if not choice:
        return pending('no unique reading at this stanza and token')
    return realize(q,choice)


@dataclass(frozen=True)
class LetBase:
    """Explicit SLP1 prevocalic part, mode-vowel length and source for modeling."""
    part: str
    long: bool
    evidence: str


def let_variants(q, *, base=None, accent=None, context=None,
                 before=(), after=(), previous_finite=False, syntax=None):
    """Model Leṭ choices, without asserting a passage, even for a supplied base.

    Accent is a zero-based vowel ordinal in the finished word. The caller
    must distinguish a plain non-tiṅ predecessor from exception contexts.
    """
    from .inventory_042 import SLP
    if not isinstance(q,LexicalTinanta):
        raise ValueError('finite request required')
    compile_request(q)
    if (q.lakara!='Let' or not q.chandasi
            or q.pada not in (P,A) or q.skip_at_agama or (q.root.sanadi and base is None)
            or q.root.gatis or q.root.artha):
        raise ValueError('specify Vedic Leṭ with voice and document any sanādi base')
    if q.prayoga!='Kartari':
        from .gana_045 import karma
        kind = karma(q.root.code)
        if (q.pada!=A or q.root.sanadi or
                (q.prayoga=='Karmani' and kind not in ('sakarmaka','dvikarmaka')) or
                (q.prayoga=='Bhave' and (kind!='akarmaka' or (q.person,q.number)!=(PE[0],NU[0])))):
            raise ValueError('unlicensed nonagentive Leṭ request')
    if q.root.prefixes:
        from .families_050 import PREFIXES,junction
        if q.root.code in PREFIXES:
            raise ValueError('already prefixed lexical entry')
        for prefix in q.root.prefixes:
            if prefix=='ud':
                raise ValueError('ud requires a reviewed junction')
            junction(prefix,'a')
    if not q.let_stem:
        if base is not None:
            raise ValueError('specify a system for an explicit base')
        before,after = tuple(before) if not isinstance(before,str) else before,tuple(after) if not isinstance(after,str) else after
        return tuple(d for system in ('Lat','Lun','Lit') for d in let_variants(
            replace(q,let_stem=system),accent=accent,context=context,before=before,
            after=after,previous_finite=previous_finite,syntax=syntax))
    p = gana_profile(q.root.code)
    v = 'p' if q.pada==P else 'a'
    system = q.let_stem
    i = PE.index(q.person)*3+NU.index(q.number)
    if base is None and q.prayoga!='Kartari':
        # Recover yak before mode-vowel substitution. Ordinary kartari
        # subjunctive bases are not transferable to these prayogas.
        if system!='Lat':
            return ()
        bare = replace(q,root=replace(q.root,prefixes=()),lakara='Lat',
                       let_stem=None,chandasi=False,svaras=False)
        selected = resolve(bare,p)
        if not selected:
            return ()
        _,pat,ops = selected
        op,_ = pat.split(ops,i)
        bases = {(stem(p.base,p.gana,op),True):'yak 3.1.67'}
    elif base is None:
        from .vedic_048 import modeled_base
        result = modeled_base(p,v,system)
        bases = {result[:2]:result[2]} if result else {}
        for name,pair in system_bases(p,v,system).items():
            # A Vedic active can survive where only the classical middle
            # is licensed. These four active stems occur in the padapāṭha.
            extra_active = v=='p' and (p.code,system) in {
                ('08.0008','Lat'),('05.0020','Lat'),('01.0869','Lit'),('06.0008','Lun')}
            if name=='special' and not extra_active and (v,system) not in p.licenses:
                continue
            bases.setdefault(pair,'Vedic '+name)
        if not bases:
            return ()
    else:
        if (not isinstance(base,LetBase) or not isinstance(base.part,str)
                or not SLP.fullmatch(base.part) or type(base.long) is not bool
                or not isinstance(base.evidence,str) or not base.evidence.strip()):
            raise ValueError('sourced SLP1 principal part required')
        bases = {(base.part,base.long):base.evidence}
    if context!='inferred' and (before or after or previous_finite or syntax is not None):
        raise ValueError('sentence words require inferred accent')
    if q.svaras and context=='inferred':
        from .accent_050 import ClauseContext, environment, inflect
        if accent is not None:
            raise ValueError('cannot force an inferred accent')
        inferred = environment(q.lakara,before,after,previous_finite,ClauseContext() if syntax is None else syntax)
    elif q.svaras:
        if context not in ('pada-initial','after-nonting','after-ting','protected-8.1.30'):
            raise ValueError('supply accent environment')
        if context=='after-nonting':
            if accent is not None:
                raise ValueError('unexceptional postnominal finite verb is deaccented')
        elif type(accent) is not int or accent<0:
            raise ValueError('supply lexical udātta ordinal')
    elif accent is not None or context is not None:
        raise ValueError('set svaras for an accent request')
    variants = {}
    for (part,long),evidence in bases.items():
        for choice,end in enumerate(endings(p,v,system,long,i)):
            if part+end in variants:
                continue
            pattern,ops = let_pattern(p,v,system,i,part,long,choice,'modeled')
            source = 'modeled '+system+' '+evidence
            d = derive_gana(q,p,(v,pattern,ops),citation=source)
            if context=='inferred':
                d = inflect(q,d,part,inferred,bare=part+end)
            elif q.svaras:
                from .phonology import parse
                n = sum(x in VOWELS for x in parse(d.output))
                if context=='after-nonting':
                    d = accented(d,'L'*n,source,'8.1.28')
                else:
                    if accent>=n:
                        raise ValueError('accent exceeds vowel count')
                    marks = 'L'*accent+'U'+('S'+'N'*(n-accent-2) if accent+1<n else '')
                    d = accented(d,marks,source+' '+context,'8.4.66' if 'S' in marks else '6.1.158')
            variants[part+end] = d
    return tuple(variants.values())

def let_paradigm(q, *, bases=None, **options):
    """Enumerate nine cells per requested system. Empty tuples expose missing bases.

    Supply a voice on q, or leave it unspecified to explore both. An explicit
    bases mapping associates (pada, system) with a documented LetBase.
    """
    if not isinstance(q,LexicalTinanta) or q.lakara!='Let' or not q.chandasi:
        raise ValueError('Vedic Leṭ request required')
    compile_request(q)
    systems = (q.let_stem,) if q.let_stem else ('Lat','Lun','Lit')
    voices = (q.pada,) if q.pada else ((P,A) if q.prayoga=='Kartari' else (A,))
    sources = {} if bases is None else dict(bases)
    if any(key not in {(v,s) for v in voices for s in systems} or not isinstance(value,LetBase)
           for key,value in sources.items()):
        raise ValueError('principal part outside the requested paradigm')
    if q.svaras:
        options.setdefault('context','inferred')
    return {(v,s,person,number):let_variants(
                replace(q,pada=v,let_stem=s,person=person,number=number),
                base=sources.get((v,s)),**options)
            for v in voices for s in systems for person in PE for number in NU
            if q.prayoga!='Bhave' or (person,number)==(PE[0],NU[0])}
