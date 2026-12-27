"""Class-specific principal parts. Share morphology only for reviewed variants."""
import csv
from dataclasses import replace
from importlib.resources import files

from .families_047 import readings
from .gana_045 import PRESENT, stem

# Seṭ roots with a stable heavy syllable. Short i before ch needs the
# written cch in the weak stem too. The input spelling is not that stem.
HEAVY = {
    '01.2470','01.2097','01.2162','01.2163','01.2235','01.2312','01.2418','01.2428',
    '01.2462','01.2466','01.2471','01.2473','01.2478','01.2479',
    '01.2081','01.2166','01.2201','01.2307','01.2475','01.2481','06.2046'}
CAUSATIVE = {'10.2006':'cicikk','10.2063':'cuKoq','10.2103':'qaqamp','10.2117':'qaqamB',
             '10.2158':'caknaMs','10.2169':'jagah','10.2175':'vavarh'}
PERFECT = {
    '01.2105':'RiTaai:DG:D:DG',
    '01.2376':'RiTaai:DV:!sem:!sem',
    '01.2397':'RiTaai:DV:!tel:!tel',
    '06.2011':'RiTaai:!pipicC:!pipicC:!pipicC',
}


def rows(profile, voice, recipe, data):
    c = profile.code
    if recipe[0].isdigit() and recipe[:2] != c[:2]:
        if (c,recipe) not in {('05.2000','01.0677'),('05.2004','01.1092')}:
            raise ValueError(c)
        target = data[recipe]
        for (v,la),(pat,ops) in target.licenses.items():
            if voice == v:
                parts = ('!'+stem(target.base,target.gana,op) for op in ops)
                yield la, ':'.join((pat.name,*parts))
        return
    if c in ('01.2441','01.2476','04.2010'):
        # Optional śap affects only the present. For lexicalized prefixes
        # preserve the augment site and the independent perfect reduplication.
        if c!='04.2010':
            yield from readings(profile,voice,recipe,data)
        target = data[{'01.2441':'04.0022','01.2476':'04.0107','04.2010':'04.0042'}[c]]
        prefix = {'01.2441':'','01.2476':'saM','04.2010':'aDyava'}[c]
        for (v,la),(pat,ops) in target.licenses.items():
            if v!=voice or (la in PRESENT and c!='04.2010'):
                continue
            parts = ('!'+prefix+stem(target.base,target.gana,op) for op in ops)
            yield la, ':'.join((pat.name,*parts))
        return
    if recipe=='Stop:tva':
        for la in ('Lat','Lot','Lan'):
            yield la, ('Stopcanti' if la=='Lat' else 'Stopc')+':!tvana:!tvaN:!tvaY'
        yield 'VidhiLin','C:='
        yield 'AshirLin','Y:!tvac'
        yield 'Lit','RiTaai:D:D:D'
        for la in ('Lrt','Lrn','Lut'):
            yield la,'it:='
        yield 'Lun','Is:='
        return
    yield from readings(profile,voice,recipe,data)
    if c=='01.2015':
        for la in ('Lrt','Lrn'):
            yield la,'satva:!Jyo'
        yield 'Lut','t:!Jyo'
        yield 'AshirLin','zQ:!Jyo'
        yield 'Lit','RD:!juJyuv'
        yield 'Lun','ZQ:!Jyo'
    if c=='01.2164':
        for la in ('Lrt','Lrn','Lut'):
            yield la,'it:!heW'
        yield 'AshirLin','Y:!heW'
        yield 'Lit','RiTaai:!jiheW:!jiheW:!jiheW'
        yield 'Lun','Is:!heW'
    if c=='08.2005':
        for la in ('Lrt','Lrn','Lut'):
            yield la,'it:!en'
        yield 'AshirLin','Y:!in'
        yield 'Lit','RiTaai:!iyen:!In:!iyen'
        yield 'Lun','Is:!in'
    if c in ('01.2115','01.2118'):
        part = recipe[1:]
        for la in ('Lrt','Lrn','Lut'):
            yield la,'it:!'+part
        yield 'AshirLin','Y:!'+part
        yield 'Lun','Is:!'+part
        yield 'Lit','RiTaai:'+':'.join(['!'+part[:2]+part]*3)
    if c in ('01.2444','01.2454','04.2047'):
        yield 'Lit', {'01.2444':'RiTaai:!juJUz:!juJUz:!juJUz',
                      '01.2454':'RD:D','04.2047':'RiTaai:DG:D:DG'}[c]
        yield 'Lun', {'01.2444':'Is:=','01.2454':'IsD:=','04.2047':'Is:G'}[c]
    if c in ('01.2305','01.2306'):
        yield 'Lit','RiTaai:DG:D:DG' if c=='01.2305' else 'RiTaai:!cacCarp:!cacCfp:!cacCarp'
        yield 'Lun','Is:'+('!carp' if c=='01.2305' else '!cCarp')
    if c in ('01.2020','01.2140'):
        part = '!Dav' if c=='01.2020' else '!mArj'
        for la in ('Lrt','Lrn','Lut'):
            yield la, 'it:'+part
        yield 'AshirLin','Y:='
        yield 'Lit','VocalicUi:!duD' if c=='01.2020' else 'RiTaai:!mamArj:!mamfj:!mamArj'
        yield 'Lun','Is:!DAv' if c=='01.2020' else 'Is:!mArj'
    if c=='10.2013':
        yield 'Lun','T:!raraNG'
    if c in HEAVY or c in PERFECT:
        yield 'Lit', PERFECT.get(c,'RiTaai:D:D:D')
        if c == '06.2011':
            for la in ('Lrt','Lrn','Lut'):
                yield la,'it:!picC'
            yield 'AshirLin','Y:!picC'
            yield 'Lun','Is:!picC'
        elif c in ('01.2376','01.2397'):
            yield 'Lun','Is:V'
        else:
            yield 'Lun','Is:=' if c == '01.2481' else 'Is:G'
    if c in ('10.2089','10.2096','10.2134'):
        yield 'Lun','T:!'+{'10.2089':'jugurd','10.2096':'dIdan','10.2134':'tUtul'}[c]
    if c in CAUSATIVE:
        yield 'Lun','T:!'+CAUSATIVE[c]
    if c == '05.2002':
        yield 'Lun','Z:!drO'
        yield 'Lit','VocalicU:!dudr'
        yield 'AshirLin','Y:!drU'
        for la in ('Lrt','Lrn'):
            yield la,'satva:!dro'
        yield 'Lut','t:!dro'


def extend(data,install):
    with files('sanskrit_engine').joinpath('data','sources_048.tsv').open(encoding='utf8') as stream:
        for code,base,voices,recipe,ref,token in csv.reader(stream,delimiter='\t'):
            p = data[code]
            if (not p.supplemental or p.licenses or p.cited or p.base != base or not token or
                    voices not in ('a','p','pa') or
                    (p.declared != '-' and set(voices)-set(p.declared))):
                raise ValueError(code)
            flags = tuple(x for x in p.flags if x != 'no-supported-class-witness')
            data[code] = replace(p, flags=flags+('review-048',ref),
                                 declared=voices if p.declared=='-' else p.declared)
            for v in voices:
                if code=='01.2441':
                    ref = 'DP:04.0022'
                if code in ('01.2020','01.2140'):
                    ref = 'DP:10.0372' if code=='01.2020' else 'DP:10.0386'
                evidence = 'DP:'+recipe if recipe[0].isdigit() else ref
                for la,expr in rows(p,v,recipe,data):
                    if code=='01.2441' and la in PRESENT:
                        evidence = 'VCP:8406'
                    install(code,v,la,expr,evidence)
                if not all((v,la) in data[code].licenses for la in PRESENT):
                    raise ValueError((code,v))
