"""Additional strong, weak and prevocalic alternations for finite verbs."""
from .gana_045 import Pattern

EXTRA = {}


def family(la, voice, name, endings, groups='000000000'):
    key = la, voice, name
    if key in EXTRA:
        raise ValueError(key)
    EXTRA[key] = Pattern(name, tuple(endings.split()), groups)


# Indices select the strong, weak and prevocalic parts in each license.
# Retain only families used in the reviewed rows.

# Lan ātmanepada
family('Lan', 'a', 'Kar', 'uta vAtAm vata uTAH vATAm uDvam vi vahi mahi', '000000000')
family('Lan', 'a', 'Long', 'ta tAm ta TAH TAm Dvam e vahi mahi', '000000100')
family('Lan', 'a', 'Shi', 'ta AtAm rata TAH ATAm Dvam i vahi mahi', '010010100')
family('Lan', 'a', 'StopD', 'Da AtAm ata DAH ATAm Dvam i vahi mahi', '011012111')
family('Lan', 'a', 'StopQ', 'Qa AtAm ata QAH ATAm Qvam i vahi mahi', '011012111')
family('Lan', 'a', 'Stopw', 'wa AtAm ata WAH ATAm Qvam i vahi mahi', '011012111')
family('Lan', 'a', 'Vowel', 'ta AtAm ata TAH ATAm Dvam i vahi mahi', '011010200')

# Lan parasmaipada
family('Lan', 'p', 'Kar', 'ot utAm van oH utam uta avam va ma', '011011011')
family('Lan', 'p', 'Nasal', 'n tAm an n tam ta nam nva nma', '012011000')
family('Lan', 'p', 'NasalU', 'n tAm uH n tam ta nam nva nma', '012011000')
family('Lan', 'p', 'Red', 't tAm uH H tam ta am va ma', '012011311')
family('Lan', 'p', 'RedR', 'H tAm uH H tam ta am va ma', '012011211')
family('Lan', 'p', 'SaMst', 'n tAm an n tam ta am va ma', '012011222')
family('Lan', 'p', 'Shas', 't wAm uH H wam wa am va ma', '012011211')
family('Lan', 'p', 'StopDank', 'k DAm an k Dam Da am va ma', '012011322')
family('Lan', 'p', 'StopDant', 't DAm an H Dam Da am va ma', '012011322')
family('Lan', 'p', 'StopDuHt', 't DAm uH H Dam Da am va ma', '012011322')
family('Lan', 'p', 'StopQanw', 'w QAm an w Qam Qa am va ma', '012011322')
family('Lan', 'p', 'Stoptant', 't tAm an H tam ta am va ma', '012011322')
family('Lan', 'p', 'StoptuHk', 'k tAm uH k tam ta am va ma', '012011322')
family('Lan', 'p', 'StoptuHt', 't tAm uH H tam ta am va ma', '012011322')
family('Lan', 'p', 'StopwuHw', 'w wAm uH w wam wa am va ma', '012011322')
family('Lan', 'p', 'Vowel', 't tAm an H tam ta am va ma', '012011311')

# Lat parasmaipada
family('Lat', 'p', 'Exist', 'ti taH anti i TaH Ta mi vaH maH', '011011011')
family('Lat', 'p', 'Han', 'nti taH anti Msi TaH Ta nmi nvaH nmaH', '012011000')

# Lit parasmaipada
family('Lit', 'p', 'VocalicRTa', 'Ara ratuH ruH arTa raTuH ra ara fva fma', '000000000')
family('Lit', 'p', 'VocalicRiTa', 'Ara ratuH ruH ariTa raTuH ra ara fva fma', '000000000')
family('Lit', 'p', 'VocalicU', 'Ava uvatuH uvuH oTa uvaTuH uva ava uva uma', '000000000')
family('Lit', 'p', 'VocalicUi', 'Ava uvatuH uvuH aviTa uvaTuH uva ava uviva uvima')

# Lot ātmanepada
family('Lot', 'a', 'Long', 'tAm tAm tAm sva TAm Dvam E vahE mahE', '000000100')
family('Lot', 'a', 'MidDsvaD', 'DAm AtAm atAm sva ATAm Dvam E AvahE AmahE', '011213444')
family('Lot', 'a', 'MidDzvaD', 'DAm AtAm atAm zva ATAm Dvam E AvahE AmahE', '011213444')
family('Lot', 'a', 'MidQzvaQ', 'QAm AtAm atAm zva ATAm Qvam E AvahE AmahE', '011213444')
family('Lot', 'a', 'MidtsvaD', 'tAm AtAm atAm sva ATAm Dvam E AvahE AmahE', '011213444')
family('Lot', 'a', 'MidtzvaD', 'tAm AtAm atAm zva ATAm Dvam E AvahE AmahE', '011213444')
family('Lot', 'a', 'MidwzvaD', 'wAm AtAm atAm zva ATAm Dvam E AvahE AmahE', '011213444')
family('Lot', 'a', 'MidwzvaQ', 'wAm AtAm atAm zva ATAm Qvam E AvahE AmahE', '011213444')
family('Lot', 'a', 'Shi', 'tAm AtAm ratAm zva ATAm Dvam E AvahE AmahE', '010010111')

# Lot parasmaipada
family('Lot', 'p', 'As', 'tu tAm antu Di tam ta Ani Ava Ama', '011211000')
family('Lot', 'p', 'CmdDAtantun', 'DAt DAm antu DAt Dam Da Ani Ava Ama', '001000222')
family('Lot', 'p', 'CmdDAtatun', 'DAt DAm atu DAt Dam Da Ani Ava Ama', '001000222')
family('Lot', 'p', 'CmdQAtantun', 'QAt QAm antu QAt Qam Qa Ani Ava Ama', '001000222')
family('Lot', 'p', 'CmdtAtatuR', 'tAt tAm atu tAt tam ta ARi Ava Ama', '001000222')
family('Lot', 'p', 'CmdtAtatun', 'tAt tAm atu tAt tam ta Ani Ava Ama', '001000222')
family('Lot', 'p', 'CmdwAtantuR', 'wAt wAm antu wAt wam wa ARi Ava Ama', '001000222')
family('Lot', 'p', 'CmdwAtantun', 'wAt wAm antu wAt wam wa Ani Ava Ama', '001000222')
family('Lot', 'p', 'CmdwAtatuR', 'wAt wAm atu wAt wam wa ARi Ava Ama', '001000222')
family('Lot', 'p', 'CmdwAtatun', 'wAt wAm atu wAt wam wa Ani Ava Ama', '001000222')
family('Lot', 'p', 'Give', 'Atu tAm atu hi tam ta Ani Ava Ama', '010211000')
family('Lot', 'p', 'Han', 'ntu tAm antu hi tam ta nAni nAva nAma', '012311000')
family('Lot', 'p', 'Kar', 'otu utAm vantu u utam uta avARi avAva avAma', '011111000')
family('Lot', 'p', 'LongR', 'tu tAm ntu tAt tam ta Ri va ma', '000000000')
family('Lot', 'p', 'Longn', 'tu tAm ntu tAt tam ta ni va ma', '000000000')
family('Lot', 'p', 'NasalHi', 'tu tAm atu hi tam ta Ani Ava Ama', '000100000')
family('Lot', 'p', 'NasalR', 'Atu ItAm antu ARa Itam Ita Ani Ava Ama', '000100000')
family('Lot', 'p', 'Nasaln', 'Atu ItAm antu Ana Itam Ita Ani Ava Ama', '000100000')
family('Lot', 'p', 'RedA', 'Atu tAm atu Ahi tam ta Ani Ava Ama', '010011000')
family('Lot', 'p', 'Sas', 'tu tAm antu Di tam ta Ani Ava Ama', '000100000')
family('Lot', 'p', 'StrongD', 'tu tAm antu Di tam ta Ani Ava Ama', '012311444')
family('Lot', 'p', 'StrongJ', 'tu tAm atu Di tam ta Ani Ava Ama', '012311222')
family('Lot', 'p', 'StrongU', 'tu tAm antu hi tam ta Ani Ava Ama', '012111333')
family('Lot', 'p', 'StrongUR', 'tu tAm antu hi tam ta ARi Ava Ama', '012111333')
family('Lot', 'p', 'WeakHi', 'tu tAm atu hi tam ta ARi Ava Ama', '012111000')

# Lun ātmanepada
family('Lun', 'a', 'CinKsa', 'i AtAm anta aTAH ATAm aDvam i Avahi Amahi', '011111111')
family('Lun', 'a', 'CinTheme', 'i etAm anta aTAH eTAm aDvam e Avahi Amahi', '011111111')
family('Lun', 'a', 'CinVah', 'i AtAm ata QAH ATAm Qvam i vahi mahi', '011212111')
family('Lun', 'a', 'Pad', 'i sAtAm sata TAH sATAm Dvam si svahi smahi', '011112111')
family('Lun', 'a', 'Vah', 'Qa AtAm ata QAH ATAm Qvam i vahi mahi', '011010111')

# Lun parasmaipada
family('Lun', 'p', 'LongI', 'It IzwAm IzuH IH Izwam Izwa Izam Izva Izma', '000000000')

# VidhiLin parasmaipada
family('VidhiLin', 'p', 'NuOpt', 'uyAt uyAtAm uyuH uyAH uyAtam uyAta uyAm uyAva uyAma', '000000000')


def extend_profiles(data, *, run50=False):
    """Overlay reviewed licenses before the public immutable index is exposed."""
    import csv
    from dataclasses import replace
    from importlib.resources import files
    from types import MappingProxyType
    from .gana_045 import LAS, PATTERNS, PRESENT, stem, sounds

    patterns = {**PATTERNS, **EXTRA}
    directory = files('sanskrit_engine').joinpath('data')

    def install(code, voice, la, expression, evidence):
        profile = data[code]
        name, *ops = expression.split(':')
        pattern = patterns[la, 'a' if voice == 'k' else voice, name]
        if (voice, la) in profile.licenses or len(ops) != int(max(pattern.groups)) + 1:
            raise ValueError((code, voice, la, expression))
        for op in ops:
            sounds(stem(profile.base, profile.gana, op))
        licenses = dict(profile.licenses)
        licenses[voice, la] = pattern, tuple(ops)
        flags = tuple(dict.fromkeys((*profile.flags, evidence)))
        data[code] = replace(profile, licenses=MappingProxyType(licenses), flags=flags)

    with directory.joinpath('families_046.tsv').open(encoding='utf8') as stream:
        for code, voice, la, expr in csv.reader(stream, delimiter='\t'):
            if data[code].supplemental or voice not in 'pak' or la not in LAS:
                raise ValueError(code)
            install(code, voice, la, expr, 'extended-family')

    # The lexical table and the paradigm generator disagree on the entire
    # pada. Use the source's middle seṭ reading and label the inference.
    for code, part, perfect in [('01.0150','N','!jajamB'), ('01.0248','Bhu','D'),
                                ('01.0946','Bhu','D')]:
        for la, name in zip(LAS, ('T','T','T','T','it','it','it','izD','RD','IsD')):
            install(code, 'a', la, name+':'+(perfect if la == 'Lit' else part), 'middle-set-inference')

    vedic = data['02.2018']
    data[vedic.code] = replace(vedic, flags=('vedic-lat-only', 'RV1.173.6d', 'RV6.13.3b'))
    with directory.joinpath('sources_046.tsv').open(encoding='utf8') as stream:
        for row in csv.DictReader(stream, delimiter='\t'):
            code, base, source, voices, value = row.values()
            profile = data[code]
            if (not profile.supplemental or profile.base != base or profile.cited or
                    voices not in ('a','p','pa') or
                    (profile.declared != '-' and set(voices)-set(profile.declared))):
                raise ValueError(row)
            flags = tuple(x for x in profile.flags if x != 'no-supported-class-witness')
            data[code] = replace(profile, flags=flags,
                                 declared=voices if profile.declared == '-' else profile.declared)
            if source.startswith('DP:'):
                target = data[source[3:]]
                if (target.supplemental or target.gana != profile.gana or
                        target.base != base or not value):
                    raise ValueError(row)
                for (voice, la), (pattern, ops) in target.licenses.items():
                    if voice in voices:
                        install(code, voice, la, ':'.join((pattern.name, *ops)), source)
            elif source.startswith(('VCP:', 'SKD:')):
                for voice in voices:
                    for la, expr in dictionary_rows(profile, voice, value):
                        install(code, voice, la, expr, source)
            else:
                raise ValueError(row)


    from .families_047 import extend
    extend(data, install)
    from .families_048 import extend as extend_048
    extend_048(data, install)
    from .families_049 import extend as extend_049
    extend_049(data, install)
    from .families_050 import extend as extend_050
    extend_050(data, install)
    if not run50:
        from .families_051 import extend
        extend(data, install)


def dictionary_rows(profile, voice, part):
    """License bounded paradigms from a reviewed Sanskrit dictionary stem."""
    import re
    from .gana_045 import PRESENT, grade
    g = profile.gana
    for la in PRESENT:
        value = part
        name = 'T'
        if profile.code == '01.2001':
            name = {'Lat':'AA', 'Lan':'AA', 'Lot':'LongR', 'VidhiLin':'C'}[la]
        elif g in (5, 8):
            name = 'Nuuv' if g == 5 else 'Nuv'
            if la == 'VidhiLin':
                name = 'C'
                value += 'u' if voice == 'p' else ('uv' if g == 5 else 'v')
        elif g == 9:
            name = 'Na'
            if la == 'VidhiLin':
                name = 'C'
                if voice == 'p':
                    value += 'I'
        elif la == 'Lot' and voice == 'p' and re.search(r'[rzfF][aAiIuUfFeEoOkKgGNpPbBmyvhM]*$', part):
            name = 'TR'
        if la == 'Lan' and value.startswith('C'):
            value = 'c'+value
        yield la, name+':!'+value

    # Distinguish roots with aniṭ or variable iṭ from regular consonant
    # seṭ entries. Never transport an aorist or a perfect across homonyms.
    if profile.code in ('06.2024','06.2027','06.2031') or profile.base[-2:-1] in ('I','U','F'):
        # Kuṭādi and heavy penultimate vowels block the light-upadhā grade.
        base = profile.base
    elif g == 10 or profile.code == '01.2366':
        base = part
    else:
        base = grade(profile.base)
    if profile.code == '01.2001':
        yield 'Lit','RiTaOi:!daDr:!daDr:!daDr'
        yield 'Lun','Sis:='
        yield 'Lrt','anit:='
        yield 'Lrn','anit:='
        yield 'Lut','t:='
        yield 'AshirLin','Y:='
        return
    if profile.code in ('01.2011','01.2311','09.2003','09.2006','09.2018'):
        return
    if g == 9:
        return
    for la in ('Lrt','Lrn','Lut'):
        part_for_tense = 'c'+base if la == 'Lrn' and base.startswith('C') else base
        yield la, 'it:!'+part_for_tense
    if voice == 'a':
        yield 'AshirLin', 'izD:!'+base
    elif g != 10:
        yield 'AshirLin', 'Y:='
    elif profile.code not in ('10.2004','10.2005'):
        yield 'AshirLin', 'Y:='
    if g == 10:
        yield 'Lit', 'Aux:!'+part
    elif profile.code in PERFECT:
        yield 'Lit', PERFECT[profile.code]
    if profile.code in CAUSATIVE_AORIST:
        yield 'Lun', 'T:!'+CAUSATIVE_AORIST[profile.code]
    elif profile.code in IS_AORIST:
        yield 'Lun', ('Is:' if voice=='p' else 'IsD:')+'!'+('cCad' if base=='Cad' else base)


# The dictionary attests at least a principal part for these branches.
# The rest of the row is modeled and must not be counted as nine citations.
IS_AORIST = frozenset("""
01.2035 01.2071 01.2087 01.2104 01.2125 01.2179 01.2188 01.2218
01.2219 01.2232 01.2253 01.2288 01.2304 01.2331 01.2333 01.2344
01.2346 01.2347 01.2364 01.2366 01.2374 01.2384 01.2389 01.2399
01.2412 01.2414 01.2416 01.2421 01.2422 01.2443 01.2467 01.2480
04.2014 04.2026 04.2052 06.2024 06.2026 06.2027 06.2031
""".split())
CAUSATIVE_AORIST = {'10.2005':'cIkar','10.2007':'cikizk','10.2080':'pUpuR',
                    '10.2086':'vavast','10.2120':'tastam','10.2135':'cacarv','10.2138':'SuSulv'}
PERFECT = {
    '01.2087':'RiTaai:!AnarG:!AnarG:!AnarG',
    '01.2125':'RiTaai:DG:D:DG', '01.2179':'RiTaai:DV:!beW:!beW',
    '01.2188':'RD:D', '01.2288':'RiTaai:DG:D:DG',
    '01.2374':'RiTaai:DV:D:D', '01.2421':'RiTaai:DV:D:D',
    '01.2460':'RD:!Bres', '01.2480':'RiTaai:!tratrAs:!tres:!tres',
    '04.2026':'RD:!pet', '04.2056':'RD:!Bres',
    **dict.fromkeys('01.2328 01.2331 01.2333 01.2346 01.2347 01.2399 01.2414 01.2467'.split(),
                    'RiTaai:D:D:D'),
    **dict.fromkeys('06.2024 06.2026 06.2027 06.2031'.split(), 'RiTaai:DG:D:DG'),
}
