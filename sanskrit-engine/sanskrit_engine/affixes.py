"""Typed instructional affixes for the implemented present-active domain."""
from dataclasses import dataclass
from .phonology import parse
from .it_rules import Marker, Upadesa, identify, delete_markers

@dataclass(frozen=True)
class Affix:
    name: str
    kind: str
    preserve_initial: bool = False
    nasalized: tuple[int, ...] = ()

# These are instructed forms. The jh in jhi has a downstream purpose in
# 7.1.3 and is retained in this domain. Do not infer it from surface spelling.
AFFIXES = {
    "śap": Affix("śap","vikaraṇa"),
    **{x: Affix(x,"tiṅ") for x in ("tip","tas","sip","thas","tha","mip","vas","mas")},
    "jhi": Affix("jhi","tiṅ",preserve_initial=True),
    **{x: Affix(x,"tiṅ") for x in ("ta","ātām","thās","āthām","dhvam","iḍ","vahi","mahiṅ")},
    "jha": Affix("jha","tiṅ",preserve_initial=True),
    "su": Affix("su","suP",nasalized=(1,)),
    **{x: Affix(x,"suP") for x in ("au","jas","am","auṭ","śas","ṭā","bhyām","bhis","ṅe","bhyas","ṅas","os","ām","ṅi","sup")},
    "ṅasi": Affix("ṅasi","suP",nasalized=(3,)),
    "nuṭ": Affix("nuṭ","augment",nasalized=(1,)),
    "num": Affix("num","augment",nasalized=(1,)),
}
def instruction(name: str) -> Upadesa:
    if name not in AFFIXES:
        raise ValueError("unknown instructed affix")
    affix = AFFIXES[name]
    return Upadesa(parse(name), "agama" if affix.kind == "augment" else "pratyaya",
                  "vibhakti" if affix.kind in ("tiṅ","suP") else "other",
                  affix.nasalized,
                  "Retain jh for substitution under 7.1.3" if affix.preserve_initial else None)


def markers(name: str) -> tuple[Marker, ...]:
    """Identify markers in this closed inventory of instructed affixes."""
    return identify(instruction(name)).markers


def strip_markers(name: str) -> tuple[str, ...]:
    return delete_markers(instruction(name))
