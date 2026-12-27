"""Qualified nonpresent stems. No productive class substitution."""
import csv
from dataclasses import replace
from importlib.resources import files
from .families_046 import dictionary_rows
from .gana_045 import LAS, PRESENT, stem


def links():
    with files('sanskrit_engine').joinpath('data','sources_051.tsv').open(encoding='utf8') as f:
        yield from csv.reader(f, delimiter='\t')


# Vācaspatyam gives the sixth-class present. Only nonpresent forms
# are shared here. Orthographic alternatives keep their own final.
LEXICAL = {
    '01.2095': ('jarc', 'VCP:20755', 'jajarc'),
    '01.2112': ('jarC', 'VCP:20755', 'jajarC'),
    '01.2096': ('Jarc', 'VCP:21638', 'jaJarc'),
    '01.2113': ('JarC', 'VCP:21639', 'jaJarC'),
    '01.2160': ('jarJ', 'VCP:20761', 'jajarJ'),
    '01.2222': ('vrIq', 'VCP:42795', 'vivrIq'),
}

# Continuations of reviewed seṭ branches. Perfect parts are strong,
# weak and 2sg. A single part is invariant. Middle takes the weak part.
PERFECT = {
    '01.2035':'cicIk', '01.2071':'mamArg', '01.2104':'paparc papfc paparc',
    '01.2191':'dudroq dudruq dudroq', '01.2218':'tutoq', '01.2219':'tutuqq',
    '01.2232':'pipeR', '01.2253':'cacCAd cacCad cacCad', '01.2334':'caKamb',
    '01.2344':'SaSamb', '01.2364':'sisreB sisriB sisreB', '01.2384':'cucor cucur cucor',
    '01.2389':'yayantr', '01.2391':'lulol lulul lulol', '01.2412':'rirIv',
    '01.2443':'jujoz jujuz jujoz', '01.2465':'jihiMs', '04.2014':'mamarg mamfg mamarg',
    '04.2039':'cakrAm cakram cakram', '04.2053':'baBrAS', '04.2060':'puplos puplus puplos',
    '06.2028':'cukUq', '06.2059':'pupol pupul pupol',
}
IS = {'01.2191':'droq','01.2334':'Kamb','01.2391':'lol','01.2460':'BrAs',
      '04.2056':'BrAs','04.2053':'BrAS','06.2028':'kUq','06.2059':'pol'}
THEME = {'04.2060':'plus','10.2020':'mamaYj','10.2079':'cUcuR','10.2113':'qaqamb',
         '10.2115':'tutumb','10.2118':'qiqimB'}


def perfect(parts, voice):
    split = parts.split()
    strong, weak, second = split * 3 if len(split)==1 else split
    return 'RD:!'+weak if voice=='a' else f'RiTaai:!{strong}:!{weak}:!{second}'


def extend(data, install):
    def qualify(code, base, voices):
        p = data[code]
        if (not p.supplemental or p.base!=base or p.licenses or p.cited or
                (p.declared!='-' and set(voices)-set(p.declared))):
            raise ValueError(code)
        flags = tuple(x for x in p.flags if x!='no-supported-class-witness') + ('review-051',)
        if code=='01.2029':
            flags += ('VCP:44144','preverbs:sam')
        elif code!='04.2051':
            flags += ('nonpresent-only',)
        data[code] = replace(p, flags=flags, declared=voices if p.declared=='-' else p.declared)

    for code, base, target, voices, sense in links():
        src = data[target]
        # The class 4 jur reading and class 6 jur have the same MW
        # identifier. Only the former establishes the jūr allomorph.
        if code=='06.2057' and (data[code].source!=data['04.2044'].source
                or 'DP:'+target not in data['04.2044'].flags):
            raise ValueError(code)
        bare = {'01.2029':'SyE','06.2057':'jUr'}.get(code,base)
        if src.supplemental or src.base!=bare or not sense or src.gana==10:
            raise ValueError((code,target))
        qualify(code,base,voices)
        for v in voices:
            for la in (LAS if code=='01.2029' else LAS[4:]):
                if code=='04.2004' and la not in ('Lit','Lun'):
                    continue  # śrā has competing iṭ analyses
                if code=='05.2020' and la=='Lun':
                    continue  # akṣubhat vs akṣobhīt
                pat,ops = src.licenses[v,la]
                frozen = ['!'+stem(src.base,src.gana,op) for op in ops]
                install(code,v,la,':'.join([pat.name,*frozen]),'DP:'+target)
    for la,expr in dictionary_rows(data['04.2051'],'a','BlASy'):
        if la in PRESENT:
            install('04.2051','a',la,expr,'VCP:37159')

    for code,(base,ref,part) in LEXICAL.items():
        v = 'a' if code=='01.2222' else 'p'
        qualify(code,base,v)
        for la,expr in dictionary_rows(data[code],v,base):
            if la in ('Lrt','Lrn','Lut','AshirLin'):
                install(code,v,la,expr,ref)
        install(code,v,'Lit',perfect(part,v),ref)
        install(code,v,'Lun','IsD:=' if v=='a' else 'Is:=',ref)

    # VCP 10974 separately records the simple and the -ay- branch.
    # Only the simple active nonpresent forms are licensed under this ID.
    qualify('08.2001','olaRq','p')
    for la,expr in dictionary_rows(data['08.2001'],'p','olaRq'):
        if la in ('Lrt','Lrn','Lut','AshirLin'):
            install('08.2001','p',la,expr,'VCP:10974')
    install('08.2001','p','Lit','Aux:=','VCP:10974')
    install('08.2001','p','Lun','Is:=','VCP:10974')

    for code in sorted(PERFECT.keys() | IS.keys() | THEME.keys()):
        p = data[code]
        for v in 'pa':
            if (v,'Lat') not in p.licenses:
                continue
            if code in PERFECT:
                install(code,v,'Lit',perfect(PERFECT[code],v),'perfect-model-051')
            if code in IS or code in THEME:
                expr = 'T:!'+THEME[code] if code in THEME else ('Is:!' if v=='p' else 'IsD:!')+IS[code]
                install(code,v,'Lun',expr,'aorist-model-051')
