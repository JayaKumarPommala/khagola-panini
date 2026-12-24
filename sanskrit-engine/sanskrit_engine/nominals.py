"""Bounded masculine a-stem inflection with traced suP derivation."""
from dataclasses import dataclass, asdict
from .phonology import parse, render, CONSONANTS
from .trace import Event
from .nominal_derivation import derive, SUP

CASES = tuple(SUP)
# Other cases can require stem-conditioned operations such as ṇatva.
# Restrict the compiled paradigm to explicitly listed regular examples.
EXTENDED_STEMS = frozenset(("deva", "gaja", "loka", "bāla", "aśva", "megha", "rāma"))
BASIC_CASES = frozenset(("nominative", "accusative", "vocative"))
NUMBERS = ("singular", "dual", "plural")

@dataclass(frozen=True)
class NominalResult:
    stem: str
    class_name: str
    case: str
    number: str
    output: str
    basis: str = "4.1.2"
    method: str = "bounded suP derivation"
    trace: tuple[Event, ...] = ()
    def as_dict(self):
        return asdict(self)

def inflect(stem: str, case: str, number: str, *, script: str = "iast") -> NominalResult:
    """Caller must establish that the stem is a regular masculine a-stem."""
    if case not in CASES or number not in NUMBERS:
        raise ValueError("unknown case or number")
    tokens = parse(stem, script)
    if len(tokens) < 2 or tokens[-1] != "a" or tokens[-2] not in CONSONANTS:
        raise ValueError("expected a regular consonant-final a-stem, such as rāma")
    if case not in BASIC_CASES and render(tokens, "iast") not in EXTENDED_STEMS:
        raise ValueError("this case requires a supported regular stem: " +
                         ", ".join(sorted(EXTENDED_STEMS)))
    surface, trace = derive(tokens,case,number)
    return NominalResult(stem, "regular masculine a-stem", case, number,
                         render(parse(surface),script), method="bounded suP derivation",
                         trace=trace)
