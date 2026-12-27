"""Explicit Vedic tone sequences across declared word boundaries.

This applies bounded dependent svarita, preserving supplied lexical tones;
it is not inference of recension or an unaccented word's lexical accent.
"""
from dataclasses import dataclass
from .meta_029 import svarita_after_udatta
from .phonology import parse,render,VOWELS
from .history_041 import StateHistory
from .history_040 import Reader
from .derivation_coordinator import State
from dataclasses import replace

@dataclass(frozen=True)
class VedicSequence:
    words: tuple[str,...]
    tones: tuple[tuple[str,...],...]
    evidence: str
    samhita: bool
    school: str=''
    script: str='iast'

@dataclass(frozen=True)
class VedicResult:
    words: tuple[str,...]
    tones: tuple[tuple[str,...],...]
    devanagari: str
    history: tuple

def devanagari_accents(sounds,tones):
    # Conventional sign rendering: unmarked udātta; low line anudātta;
    # upper line svarita. Independent svarita stays distinct in the vector.
    signs={'udatta':'','anudatta':'॒','svarita':'॑','independent_svarita':'॑'}
    positions=[i for i,x in enumerate(sounds) if x in VOWELS]
    if len(positions)!=len(tones) or any(t not in signs for t in tones):raise ValueError('invalid explicit tone vector')
    word=render(sounds,'devanagari')
    for i,t in reversed(tuple(zip(positions,tones))):
        j=len(render(sounds[:i+1],'devanagari'));word=word[:j]+signs[t]+word[j:]
    return word

def derive_vedic(q):
    if not isinstance(q,VedicSequence) or not q.evidence.strip() or type(q.samhita) is not bool:
        raise ValueError('explicit Vedic sequence and boundary declaration required')
    if not q.words or len(q.words)!=len(q.tones):raise ValueError('word/tone alignment required')
    if q.school not in ('','गार्ग्य','काश्यप','गालव'):raise ValueError('unknown school')
    sounds=tuple(parse(w,q.script) for w in q.words)
    for s,t in zip(sounds,q.tones):devanagari_accents(s,t) # strict validation
    if q.samhita:
        flat=sum(q.tones,())
        new=svarita_after_udatta(flat,school=q.school)
        chunks=[];offset=0
        for t in q.tones:chunks.append(new[offset:offset+len(t)]);offset+=len(t)
        result=tuple(chunks)
    else:result=tuple(svarita_after_udatta(t,school=q.school) for t in q.tones)
    # A single owner preserves the actual joined phoneme/coordinate sequence;
    # word boundaries are retained in the separately returned segmentation.
    s=State(sum(sounds,()),tones=tuple(enumerate(sum(q.tones,()))))
    h=StateHistory(s);after=replace(s,tones=tuple(enumerate(sum(result,()))))
    if s!=after:h.commit(Reader('8.4.66'),after,reads=('base',))
    return VedicResult(q.words,result,' '.join(devanagari_accents(s,t) for s,t in zip(sounds,result)),h.patches)
