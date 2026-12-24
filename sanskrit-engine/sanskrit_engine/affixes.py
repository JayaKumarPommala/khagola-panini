"""Typed instructional affixes for the implemented present-active domain."""
from dataclasses import dataclass
from .phonology import parse, render, CONSONANTS

@dataclass(frozen=True)
class Affix:
    name: str
    kind: str
    preserve_initial: bool = False
    nasalized: tuple[int, ...] = ()

@dataclass(frozen=True)
class Marker:
    index: int
    sound: str
    rule: str

# These are instructed forms. The jh in jhi has a downstream purpose in
# 7.1.3 and is retained in this domain. Do not infer it from surface spelling.
AFFIXES = {
    "śap": Affix("śap","vikaraṇa"),
    **{x: Affix(x,"tiṅ") for x in ("tip","tas","sip","thas","tha","mip","vas","mas")},
    "jhi": Affix("jhi","tiṅ",preserve_initial=True),
    "su": Affix("su","suP",nasalized=(1,)),
    **{x: Affix(x,"suP") for x in ("au","jas","am","auṭ","śas","bhyām","bhyas","os","ām","ṅi","sup")},
    "nuṭ": Affix("nuṭ","augment",nasalized=(1,)),
}
PALATAL_RETROFLEX = frozenset(("c","ch","j","jh","ñ","ṭ","ṭh","ḍ","ḍh","ṇ"))
LA_SHA_KU = frozenset(("l","ś","k","kh","g","gh","ṅ"))
TUSMA = frozenset(("t","th","d","dh","n","s","m"))

def markers(name: str) -> tuple[Marker, ...]:
    """Identify it markers in this closed set of instructed affixes."""
    if name not in AFFIXES:
        raise ValueError("unknown instructed affix")
    affix = AFFIXES[name]
    sounds = parse(name)
    found = [Marker(i,sounds[i],"1.3.2") for i in affix.nasalized]
    first = sounds[0]
    if not affix.preserve_initial:
        if first == "ṣ":
            found.append(Marker(0,first,"1.3.6"))
        elif first in PALATAL_RETROFLEX:
            found.append(Marker(0,first,"1.3.7"))
        elif first in LA_SHA_KU:
            found.append(Marker(0,first,"1.3.8"))
    last = sounds[-1]
    if last in CONSONANTS and not (affix.kind in ("tiṅ","suP") and last in TUSMA):
        found.append(Marker(len(sounds)-1,last,"1.3.3"))
    return tuple(found)

def strip_markers(name: str) -> tuple[str, ...]:
    indices = {m.index for m in markers(name)}
    # Preserve the distinction between an instructed it marker and an
    # identical unmarked surface sound until the 1.3.9 deletion pass.
    from .grammar_vm import core_grammar
    tokens = tuple("it:" + s if i in indices else s
                   for i, s in enumerate(parse(name)))
    output, _ = core_grammar().run(tokens, context={"domain": "affix"})
    return output
