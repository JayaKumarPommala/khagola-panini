"""Bounded savarṇa families for stops and basic vowels.

Uses explicit family membership. Vowel length, accent, pluta, external
articulatory distinctions and exceptional readings require contextual rules.
The caller must decide whether 1.1.69 expansion applies to the expression.
"""
from .pratyahara import expand

FAMILIES = (
    ("a","ā"),("i","ī"),("u","ū"),("ṛ","ṝ"),("ḷ",),
    ("k","kh","g","gh","ṅ"),("c","ch","j","jh","ñ"),
    ("ṭ","ṭh","ḍ","ḍh","ṇ"),("t","th","d","dh","n"),
    ("p","ph","b","bh","m"),
)

def family(sound):
    return next((f for f in FAMILIES if sound in f),(sound,))

def expand_families(sounds):
    """Expand only explicitly licensed families, preserving first-seen order."""
    return tuple(dict.fromkeys(s for sound in sounds for s in family(sound)))

def pratyahara_with_savarna(start, marker, **occurrences):
    payload = expand(start,marker,**occurrences).sounds
    return expand_families(payload)
