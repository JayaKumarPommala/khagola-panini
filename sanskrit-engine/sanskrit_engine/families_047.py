"""Variant headwords and alternate vikaraṇas with source-specific voice limits."""
import csv
from dataclasses import replace
from importlib.resources import files
from .gana_045 import PRESENT, stem
from .families_046 import dictionary_rows


# 3.1.82 changes the present-system marker only. Restore the lexical
# nasal outside that domain. Do not use the shortened stem as a new root.
SHARED = {'04.2023':'04.0159', '05.2003':'09.0006', '05.2021':'09.0009', '05.2022':'09.0009',
          '05.2023':'09.0010', '05.2024':'09.0007', '05.2025':'09.0007',
          '05.2026':'09.0008', '05.2027':'01.0677'}


def readings(p, v, recipe, data):
    if recipe[0].isdigit():
        target = data[recipe]
        if target.supplemental or target.gana != p.gana:
            raise ValueError(recipe)
        for (voice, la), (pat, ops) in target.licenses.items():
            if voice != v:
                continue
            # A shortened present stem is not the lexical input to the perfect.
            if p.base != target.base:
                ops = tuple('!' + stem(target.base, target.gana, op) for op in ops)
            if la == 'Lot' and recipe in ('09.0007','09.0008','09.0009','09.0010'):
                # Keep śnā in this series. The primary comparator selects śnu.
                yield la, 'Nasaln:'+ops[0]+':'+ops[0][:-1]
            else:
                yield la, ':'.join((pat.name,*ops))
    elif recipe[0] in '+~':
        for la, expr in dictionary_rows(p, v, recipe[1:]):
            if la in PRESENT or recipe.startswith('+'):
                yield la, expr
        if p.code in ('01.2018','01.2021'):
            # SKD 36661 and 13769, aniṭ short-u paradigms. The supplemental
            # spelling jū has long ū, the dictionary lemma is ju.
            initial = p.base[0]
            yield 'Lrt','satva:!'+initial+'o'
            yield 'Lrn','satva:!'+initial+'o'
            yield 'Lut','t:!'+initial+'o'
            yield 'AshirLin','Y:!'+initial+'U'
            red = initial+'u'+initial
            yield 'Lit','RiTaai:!'+red+'Av:!'+red+'uv:!'+red+'o'
            yield 'Lun','Z:!'+initial+'O'
        if p.code=='10.2014':
            yield 'Lun','Is:='
        if p.code in ('01.2059','01.2061','01.2089','01.2107','01.2244'):
            yield 'Lun', ('Is:' if v=='p' else 'IsD:')+'='
            yield 'Lit', 'RiTaai:D:D:D' if v=='p' else 'RD:D'
        if p.code in ('10.2058','10.2168'):
            yield 'Lun','T:'+('!cucuRq' if p.code=='10.2058' else '!dadaMh')
        if p.code=='06.2070':
            yield 'Lun','Is:!starh'
    else:
        family, part = recipe.split(':')
        if family not in ('Nu','Na'):
            raise ValueError(recipe)
        consonant = part.endswith('Bn') or part=='takzR'
        for la in PRESENT:
            if family == 'Na':
                name = 'Na'
                if la == 'VidhiLin':
                    name, part = 'C', part+'I'
            elif la == 'VidhiLin':
                name = 'C'
                part += 'u' if v == 'p' else 'v'
            else:
                name = 'Nuuv' if consonant else 'Nuv'
                if la == 'Lot' and not consonant and v == 'p':
                    name += '0'
            yield la, name+':!'+part
        if p.code=='09.2019':
            for la in ('Lrt','Lrn','Lut'):
                yield la,'it:G'
            yield 'AshirLin','Y:!spIr'
            yield 'Lit','RiTaai:DV:DG:DG'
            yield 'Lun','Is:V'
    if p.code in SHARED:
        target = data[SHARED[p.code]]
        for (voice, la), (pat, ops) in target.licenses.items():
            if voice==v and la not in PRESENT:
                parts = ('!'+stem(target.base,target.gana,op) for op in ops)
                yield la, ':'.join((pat.name,*parts))
    if p.code=='08.2002':
        for la in ('Lrt','Lrn','Lut'):
            yield la,'it:='
        yield 'AshirLin','Y:=' if v=='p' else 'izD:='
        yield 'Lit','RiTaai:DV:D:DV' if v=='p' else 'RD:D'
        yield 'Lun','Is:=' if v=='p' else 'IsD:='


def extend(data, install):
    with files('sanskrit_engine').joinpath('data','sources_047.tsv').open(encoding='utf8') as stream:
        for code, base, voices, recipe, source, token in csv.reader(stream, delimiter='\t'):
            p = data[code]
            if (not p.supplemental or p.licenses or p.base != base or not token or
                    voices not in ('a','p','pa') or
                    (p.declared != '-' and set(voices)-set(p.declared))):
                raise ValueError(code)
            flags = tuple(f for f in p.flags if f != 'no-supported-class-witness')
            data[code] = replace(p, flags=flags+('review-047',source),
                                 declared=voices if p.declared=='-' else p.declared)
            for v in voices:
                count = 0
                for la, expr in readings(p, v, recipe, data):
                    evidence = 'DP:'+recipe if recipe[0].isdigit() else source
                    if code in SHARED and la not in PRESENT:
                        evidence = 'DP:'+SHARED[code]
                    install(code, v, la, expr, evidence)
                    count += 1
                if not count:
                    raise ValueError((code,v))
