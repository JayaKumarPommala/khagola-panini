"""Explicit metarule operations for phonological and nominal coordinates."""
from .phonology import VOWELS, ALL
from .tripadi import is_tripadi, rule_key
from .visibility import tripadi_visible

SUP = (
    ("सु","औ","जस्"),("अम्","औट्","शस्"),
    ("टा","भ्याम्","भिस्"),("ङे","भ्याम्","भ्यस्"),
    ("ङसि","भ्याम्","भ्यस्"),("ङस्","ओस्","आम्"),
    ("ङि","ओस्","सुप्"),
)
CASES=("nominative","accusative","instrumental","dative","ablative","genitive","locative")
NUMBERS=("singular","dual","plural")

def sup(case,number,*,nominal_base):
    """4.1.2: the ordered seven-by-three suP teaching inventory."""
    if type(nominal_base) is not bool:raise ValueError("explicit nominal classification required")
    if case not in CASES or number not in NUMBERS:raise ValueError("invalid case or number")
    return SUP[CASES.index(case)][NUMBERS.index(number)] if nominal_base else None

def single_edges(segments):
    """1.1.21: one segment fulfills both initial and final coordinates."""
    seg=tuple(segments)
    if not seg or not set(seg)<=ALL:raise ValueError("invalid segments")
    return (0,0) if len(seg)==1 else (0,len(seg)-1)

def accent_run(tones,*,samhita):
    """1.2.39: consecutive anudātta following svarita becomes ekaśruti.

    The original tone chain is used for the whole run; no global recitation
    system or register-specific exceptions are inferred.
    """
    if type(samhita) is not bool:raise ValueError("explicit samhita flag")
    out=list(tones)
    if not samhita:return tuple(out)
    active=False
    for i,t in enumerate(tones):
        if t=="anudatta" and active:out[i]="ekasruti"
        else:active=t in {"svarita","independent_svarita"}
    return tuple(out)

def sannatara(tones):
    """1.2.40: anudātta preceding udātta or svarita becomes sannatara."""
    return tuple("sannatara" if t=="anudatta" and i+1<len(tones) and
                 tones[i+1] in {"udatta","svarita","independent_svarita"} else t for i,t in enumerate(tones))

def asiddhavat_visible(writer,reader):
    """6.4.22: internal reads in 6.4.23–128 hide other internal edits."""
    lo,hi=rule_key("6.4.23"),rule_key("6.4.129")
    w,q=rule_key(writer),rule_key(reader)
    return not (lo<=w<hi and lo<=q<hi)

def purvatrasiddha_visible(writer,reader):
    """8.2.1: expose a completed prior Tripādī write only to later readers."""
    return tripadi_visible(writer,reader)

def adhikara_marked(tone):
    """1.3.11: recognize the svarita instruction marking a governing term."""
    return tone=="svarita"
