"""Identify a Rigvedic finite reading by unaccented surrounding text.

This is retrieval. Keep it separate from the productive accent predictor.
The index stores only context fingerprints and token identifiers.
"""
import base64
import csv
from functools import lru_cache
from hashlib import sha256
from importlib.resources import files
import json
from .accent_048 import words
from .grammar_042 import LexicalTinanta
from .rigveda_047 import vedic_readings,realize,candidates


def fingerprint(previous,before,after):
    spans = [tuple(words(seq)) for seq in (previous,before,after)]
    payload = json.dumps(spans,ensure_ascii=False,separators=(',',':')).encode('utf8')
    return base64.urlsafe_b64encode(sha256(payload).digest()[:16]).decode('ascii').rstrip('=')


@lru_cache(maxsize=1)
def concordance():
    with files('sanskrit_engine').joinpath('data','contexts_050.tsv').open(encoding='utf8') as f:
        return dict(csv.reader(f,delimiter='\t'))


def match_vedic_context(q,*,previous,before,after):
    """Return agreeing witnesses, or () on absent or conflicting contexts.

    Pass the preceding pāda within the stanza (empty at its start), and
    both sides of the verb in this pāda, using the segmented DCS spelling.
    No verse number, token ID, verb surface, or accent labels are inputs.
    """
    if not isinstance(q,LexicalTinanta) or not q.svaras:
        raise ValueError('accented finite request required')
    key = fingerprint(previous,before,after)
    rows = [r for r in vedic_readings(q) if concordance().get(r.token)==key]
    if len({(r.system,r.branch,r.marks) for r in rows})!=1:
        return ()
    selection = dict(candidates(q,rows[0].system))[rows[0].branch]
    return tuple(realize(q,(r,selection)) for r in rows)
