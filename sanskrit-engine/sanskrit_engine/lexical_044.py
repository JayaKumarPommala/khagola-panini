"""Identity-bound lexical qualification; lexical evidence is not a derivation.

Source: ashtadhyayi-com/data, dhatu/data.txt, revision
1ad4bfdf66bf73763e4be689d37382e46288bfe4 (credit ashtadhyayi.com).
The supplemental inventory has no equivalent stable IDs in this source.
"""
from dataclasses import dataclass
from functools import lru_cache
from importlib.resources import files
from collections import defaultdict
from types import MappingProxyType
import csv
from .inventory_042 import root, root_inventory
from .input_adapter import _TO_IAST
from .phonology import parse, render, VOWELS
from .it_rules import Upadesa, identify, delete_markers

SOURCE_REVISION='1ad4bfdf66bf73763e4be689d37382e46288bfe4'
P='Parasmaipada'; A='Atmanepada'
PADA={'P':(P,), 'A':(A,), 'U':(P,A)}
SETTVA={'S':'seṭ','A':'aniṭ','V':'veṭ'}
KARMA={'A':'akarmaka','S':'sakarmaka','D':'dvikarmaka'}

@dataclass(frozen=True)
class LexemeEvidence:
    code: str
    gana: str
    source_kind: str
    upadesa: str
    instruction_sounds: tuple
    it_markers: tuple
    accent_positions: tuple
    marker_deleted: str|None
    canonical_root: str|None
    source_padas: tuple
    general_settva: str
    transitivity: str
    source_tags: tuple
    possible_same_instruction: tuple
    pada_candidate: tuple
    blockers: tuple

@lru_cache(maxsize=1)
def source_rows():
    with files('sanskrit_engine').joinpath('data','lexical_source_044.tsv').open(encoding='utf8',newline='') as f:
        rows=list(csv.DictReader(f,delimiter='\t'))
    result={r['code']:MappingProxyType(r) for r in rows}
    if len(result)!=len(rows) or set(result)!={e.code for e in root_inventory().values() if e.source=='dhatupatha_042.tsv'}:
        raise ValueError('lexical source identities differ from pinned primary inventory')
    for code,row in result.items():
        e=root_inventory()[code]
        if int(row['gana'])!=int(code[:2]) or (row['pada']=='-')!=e.gap:
            raise ValueError('lexical source gaṇa/gap mismatch: '+code)
        if not e.gap and (row['pada'] not in PADA or row['settva'] not in SETTVA or row['karma'] not in KARMA):
            raise ValueError('unknown source lexical flag: '+code)
    return MappingProxyType(result)

@lru_cache(maxsize=1)
def _same_instruction():
    groups=defaultdict(list)
    for e in root_inventory().values():
        if not e.gap:groups[e.gana,e.upadesa].append(e.code)
    return groups

def _instruction(raw):
    sounds=[];nasal=[];accents=[]
    for c in raw:
        if c=='~':
            if not sounds or sounds[-1] not in VOWELS:raise ValueError('nasal mark without vowel')
            nasal.append(len(sounds)-1)
        elif c in ('\\','^'):
            if not sounds or sounds[-1] not in VOWELS:raise ValueError('accent without vowel')
            accents.append((len(sounds)-1,'anudatta' if c=='\\' else 'svarita'))
        else:sounds.append(_TO_IAST[c])
    return tuple(sounds),tuple(nasal),tuple(accents)

@lru_cache(maxsize=None)
def qualify_lexeme(code):
    e=root(code);row=source_rows().get(code);block=[]
    sounds=();markers=();accents=();base=None;candidate=()
    try:
        sounds,nasal,accents=_instruction(e.upadesa)
        form=Upadesa(sounds,'dhatu',nasalized=nasal)
        markers=identify(form).markers
        removed=delete_markers(form)
        if removed:base=render(removed)
        else:block.append('marker deletion has empty base; interpretation required')
        indices={m.index for m in markers}
        # Pada designations are candidates, not an unconditional semantic license.
        if any(m.sound=='ṅ' for m in markers) or any(i in indices and a=='anudatta' for i,a in accents):candidate=(A,)
        elif any(m.sound=='ñ' for m in markers) or any(i in indices and a=='svarita' for i,a in accents):candidate=(P,A)
        else:candidate=(P,)
    except (ValueError,KeyError) as exc:block.append('instruction interpretation: '+str(exc))
    source_kind='supplemental-unmatched';canonical=None;padas=();settva=karma='unknown';tags=()
    if row:
        try:
            source_sounds=parse(row['aupadeshik'].replace('ँ','').replace('॒','').replace('॑',''),'devanagari')
            if source_sounds!=sounds:raise ValueError('source upadeśa phonemes differ')
            if row['aupadeshik'].count('ँ')!=e.upadesa.count('~'):
                block.append('source nasal-marker count differs; accent/marker review required')
            canonical=render(parse(row['dhatu'],'devanagari'))
            padas=PADA[row['pada']];settva=SETTVA[row['settva']];karma=KARMA[row['karma']]
            tags=tuple(filter(None,row['tags'].split(',')))
            source_kind='primary-aligned'
        except ValueError as exc:
            source_kind='primary-conflict';block.append(str(exc))
    else:
        block.append('no ashtadhyayi.com ID; separate MW evidence available via gana_profile')
    if padas and candidate and padas!=candidate:block.append('marker-based pada candidate differs from lexical source')
    if e.antargana:block.append('antargaṇa-specific conditions: '+e.antargana)
    if e.prescribed_prefixes:block.append('prescribed prefix requires contextual realization')
    if settva=='veṭ':block.append('veṭ requires affix-specific choice')
    if any('विकल्प' in tag for tag in tags):block.append('lexical optionality requires contextual choice')
    if e.source.startswith('extra'):
        block.append('supplemental instruction may not use primary marker conventions')
    return LexemeEvidence(code,e.gana,source_kind,e.upadesa,sounds,markers,accents,base,canonical,padas,settva,karma,tags,
        tuple(c for c in _same_instruction()[e.gana,e.upadesa] if c!=code),candidate,tuple(block))

# Explicitly reviewed thematic allomorphs, NOT full-word tables. Source root
# identity/pada verified against the pinned row; individual forms are tested
# separately. Do not infer stems of unreviewed homonyms or optional classes.
REVIEWED_THEMES={
 '01.0014':('spand','spand'), '01.0051':('khād','khād'),
 '01.0069':('nind','nind'), '01.0091':('śaṅk','śaṅk'),
 '01.0405':('krīḍ','krīḍ'), '01.0435':('kamp','kamp'),
 '01.0553':('day','day'), '01.0617':('khel','khel'),
 '01.0643':('jīv','jīv'), '01.0685':('dhāv','dhāv'),
 '01.0689':('śikṣ','śikṣ'), '01.0690':('bhikṣ','bhikṣ'),
 '01.0694':('īkṣ','īkṣ'), '01.0696':('bhāṣ','bhāṣ'),
 '01.0853':('śubh','śobh'), '01.0863':('vṛdh','vardh'),
 '01.0916':('jval','jval'), '01.0919':('smṛ','smar'),
 '01.0985':('bhram','bhram'), '01.0995':('ruh','roh'),
 '01.1046':('hṛ','har'), '01.1141':('tyaj','tyaj'),
 '01.1145':('kṛṣ','karṣ'), '01.1153':('bhaj','bhaj'),
 '01.1160':('vas','vas'),
 '04.0010':('nṛt','nṛty'), '04.0044':('jan','jāy'),
 '04.0079':('puṣ','puṣy'), '04.0080':('śuṣ','śuṣy'),
 '04.0081':('tuṣ','tuṣy'), '04.0087':('kṣudh','kṣudhy'),
 '04.0088':('śudh','śudhy'), '04.0089':('sidh','sidhy'),
 '04.0098':('śam','śāmy'), '04.0100':('dam','dāmy'),
 '04.0101':('śram','śrāmy'), '04.0104':('klam','klāmy'),
 '04.0142':('hṛṣ','hṛṣy'), '04.0154':('kṣubh','kṣubhy'),
 '06.0006':('kṛṣ','kṛṣ'), '06.0008':('juṣ','juṣ'), '06.0011':('lajj','lajj'),
 '06.0165':('mil','mil'), '06.0166':('muc','muñc'),
 '06.0167':('lup','lump'), '06.0169':('lip','limp'),
 '06.0170':('sic','siñc'), '06.0171':('kṛt','kṛnt'),
 '10.0144':('pūj','pūjay'), '10.0259':('bhaj','bhājay'),
 '10.0272':('muc','mocay'), '10.0274':('car','cāray'),
}

def reviewed_themes():
    result={}
    for code,(label,stem) in REVIEWED_THEMES.items():
        e=qualify_lexeme(code)
        if e.source_kind!='primary-aligned' or e.canonical_root!=label or not e.source_padas:
            raise ValueError('reviewed stem identity no longer matches source: '+code)
        result[code]=(label,stem,e.source_padas)
    return result

# Only explicit affix-specific judgments, independently of general seṭ.
# Values are (future base, inserted iṭ, sibilant, agent base, agent iṭ).
REVIEWED_FUTURES={
 '01.0051':('khād',True,'ṣ','khādit',True),
 '01.0069':('nind',True,'ṣ','nindit',True),
 '01.0405':('krīḍ',True,'ṣ','krīḍit',True),
 '01.0435':('kamp',True,'ṣ','kampit',True),
 '01.0643':('jīv',True,'ṣ','jīvit',True),
 '01.0685':('dhāv',True,'ṣ','dhāvit',True),
 '01.0689':('śikṣ',True,'ṣ','śikṣit',True),
 '01.0690':('bhikṣ',True,'ṣ','bhikṣit',True),
 '01.0694':('īkṣ',True,'ṣ','īkṣit',True),
 '01.0696':('bhāṣ',True,'ṣ','bhāṣit',True),
 '01.0916':('jval',True,'ṣ','jvalit',True),
 '01.1046':('har',True,'ṣ','hart',False),
 '01.1141':('tyak',False,'ṣ','tyakt',False),
 '01.1153':('bhak',False,'ṣ','bhakt',False),
 '04.0010':('nart',True,'ṣ','nartit',True),
 '10.0144':('pūjay',True,'ṣ','pūjayit',True),
 '10.0259':('bhājay',True,'ṣ','bhājayit',True),
 '10.0272':('mocay',True,'ṣ','mocayit',True),
 '10.0274':('cāray',True,'ṣ','cārayit',True),
}
