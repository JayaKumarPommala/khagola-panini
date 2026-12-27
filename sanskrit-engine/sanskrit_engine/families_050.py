"""Reviewed spellings and lexical preverbs. Inflect before joining the prefix."""
import csv
from dataclasses import replace
from functools import lru_cache
from importlib.resources import files
from .gana_045 import VOWELS,VRDDHI,LAS,PRESENT,stem
from .families_047 import readings

ACTIVE = {'01.2258','01.2320','01.2330','01.2332'}


@lru_cache(maxsize=1)
def records():
    path = files('sanskrit_engine').joinpath('data','sources_050.tsv')
    with path.open(encoding='utf8') as f:
        return tuple(tuple(row) for row in csv.reader(f,delimiter='\t'))


PREFIXES = {c:tuple(prefix.split('+')) for c,_,_,_,prefix,_,_ in records() if prefix!='-'}

PREFIXES['01.2029'] = ('sam',)


def junction(left,right):
    """One lexical preverb boundary, rightmost first, operands in SLP1."""
    first = right[0]
    if left=='sam':
        return (('sam'+right,'1.4.80') if first in VOWELS else ('saM'+right,'8.3.23'))
    if left=='ud':
        if first=='n':
            return 'un'+right,'8.4.45'
        if first in 'kKcCwWtTpPSzs':
            return 'ut'+right,'8.4.55'
        return 'ud'+right,'1.4.80'
    if left not in ('anu','ati','ava','A','pra','upa','vi','aBi','pari','ni','aDi','su','apa'):
        raise ValueError('unsupported prefix junction')
    end = left[-1]
    if first not in VOWELS:
        return left+right,'1.4.80'
    if end.lower()==first.lower() and end in 'aAiIuU':
        return left[:-1]+end.upper()+right[1:],'6.1.101'
    if end in 'iu':
        return left[:-1]+('y' if end=='i' else 'v')+right,'6.1.77'
    if first in 'eEoO':
        return left[:-1]+VRDDHI[first]+right[1:],'6.1.89' if first=='e' else '6.1.88'
    if first in 'fF':
        return left[:-1]+'Ar'+right[1:],'6.1.91'
    if first in 'iIuU':
        return left[:-1]+('e' if first in 'iI' else 'o')+right[1:],'6.1.87'
    raise ValueError('unlicensed vowel junction')


def forms(p,v,recipe,data):
    for la,expr in readings(p,v,recipe,data):
        if p.code=='10.2108' and la not in PRESENT:
            # The curādi -ay- survives before iṭ, but drops before yās.
            expr = 'Y:!cIv' if expr=='Y:=' else expr.replace('!cIb','!cIvay')
        yield la,expr
    if p.code=='01.2320':
        yield 'Lit','RiTaai:!tatarp:!tatfp:!tatarp'
        yield 'Lun','Is:!tarp'
    if p.code=='01.2332':
        yield 'Lit','RiTaai:!jaGamB:!jaGamB:!jaGamB'
        yield 'Lun','Is:='
    if p.code=='10.2024':
        yield 'Lun','T:!ojij'
    if p.code=='10.2108':
        yield 'Lun','T:!cIciv'


def extend(data,install):
    for c,(_,_,_,_,ref) in CITATIONS.items():
        p = data[c]
        if p.licenses or p.cited or not p.supplemental:
            raise ValueError(c)
        data[c] = replace(p,flags=p.flags+('review-050','citation-050',ref))
    for c,base,voices,recipe,prefix,ref,_ in records():
        p = data[c]
        if (not p.supplemental or p.base!=base or p.licenses or p.cited or voices not in ('p','a','pa')
                or (p.declared not in ('-',voices,'pa') and c not in ACTIVE)):
            raise ValueError(c)
        flags = tuple(f for f in p.flags if f!='no-supported-class-witness')+('review-050',ref)
        if c in ACTIVE:
            if p.declared!='a' or voices!='p':
                raise ValueError(c)
            flags += ('source-corrected-pada',)
        if prefix!='-':
            flags += ('preverbs:'+prefix,)
        data[c] = replace(p,declared=voices if p.declared=='-' or c in ACTIVE else p.declared,
                          flags=tuple(dict.fromkeys(flags)))
        for v in voices:
            for la,expr in forms(p,v,recipe,data):
                install(c,v,la,expr,'DP:'+recipe if recipe[0].isdigit() else ref)
            if not all((v,la) in data[c].licenses for la in PRESENT):
                raise ValueError((c,v))


# A cited finite word does not license the rest of its row.
CITATIONS = {
    '01.2254': ('a',0,'Cand','ate','GBr:2.6.14vv'),
    '01.2257': ('a',0,'Cand','ate','GBr:2.6.14vv'),
    '01.2461': ('a',1,'cakAS','ete','FSKD:7739'),
    '02.2002': ('p',0,'gA','ti','FSKD:10445'),
    '02.2026': ('p',0,'DrA','ti','FVCP:16916'),
    '04.2059': ('p',0,'pisy','ati','FSKD:10445'),
}


def isolated(q):
    from .gana_045 import Pattern,P,A
    from .lexical_native_042 import PE,NU
    v,i,part,end,ref = CITATIONS[q.root.code]
    if (q.chandasi and q.lakara=='Lat' and q.prayoga=='Kartari'
            and q.pada==(P if v=='p' else A) and PE.index(q.person)*3+NU.index(q.number)==i
            and not (q.svaras or q.skip_at_agama or q.let_stem or q.root.artha
                     or q.root.sanadi or q.root.prefixes or q.root.gatis)):
        return v,Pattern(ref,(end,)*9,'000000000'),('!'+part,)


@lru_cache(maxsize=1)
def alternatives():
    """Different lexical analyses for comparison only. Never default aliases."""
    from types import MappingProxyType
    path = files('sanskrit_engine').joinpath('data','alternates_050.tsv')
    with path.open(encoding='utf8') as f:
        return MappingProxyType({c:(target,ref,w) for c,target,ref,w in csv.reader(f,delimiter='\t')})


def derive_alternative(q,*,target):
    """Explicitly reanalyse a bare request. The returned history starts at target."""
    from .grammar_042 import LexicalTinanta,RootRef,compile_request
    from . import derive_prakriya
    if not isinstance(q,LexicalTinanta):
        raise ValueError('finite request required')
    compile_request(q)
    entry = alternatives().get(q.root.code)
    if not entry or target!=entry[0] or q.root!=RootRef(q.root.code):
        raise ValueError('choose a documented alternate analysis of a bare root')
    return derive_prakriya(replace(q,root=RootRef(target)))
