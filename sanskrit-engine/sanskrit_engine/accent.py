"""Explicit accent annotations on phoneme positions.

No accent is inferred from unaccented text. Positions refer to an explicit
phoneme sequence, so multi-character IAST phonemes occupy one position.
"""
from dataclasses import dataclass
from .phonology import VOWELS

@dataclass(frozen=True)
class Accent:
    position: int
    kind: str
    source: str

def validate(phonemes, accents):
    seen = set()
    for a in accents:
        if not 0 <= a.position < len(phonemes) or phonemes[a.position] not in VOWELS:
            raise ValueError("accent must be on a vowel")
        if a.kind not in ("udātta","anudātta","svarita","independent-svarita"):
            raise ValueError("unknown accent kind")
        if a.position in seen or not a.source.strip():
            raise ValueError("duplicate accent or missing source")
        seen.add(a.position)
    return tuple(sorted(accents,key=lambda a:a.position))

def install(db):
    db.execute("""CREATE TABLE IF NOT EXISTS word_accent(
      run_id INTEGER NOT NULL, token INTEGER NOT NULL, position INTEGER NOT NULL,
      kind TEXT NOT NULL, source TEXT NOT NULL, PRIMARY KEY(run_id,token,position),
      FOREIGN KEY(run_id,token) REFERENCES word_analysis(run_id,token))""")

def save(db, run, token, phonemes, accents):
    checked = validate(phonemes,tuple(accents))
    install(db)
    with db:
        db.executemany("INSERT INTO word_accent VALUES(?,?,?,?,?)",
                       ((run,token,a.position,a.kind,a.source) for a in checked))
