"""A deliberately small, compiled a-stem masculine surface inflector."""
from dataclasses import dataclass, asdict
from .phonology import parse, render, CONSONANTS

# Surface endings for the explicitly selected regular masculine a-stem class.
# These are compiled forms, not a replay of all intermediate suP operations.
ENDINGS = {
    "nominative": ("aḥ", "au", "āḥ"),
    "accusative": ("am", "au", "ān"),
    "vocative": ("a", "au", "āḥ"),
}
NUMBERS = ("singular", "dual", "plural")

@dataclass(frozen=True)
class NominalResult:
    stem: str
    class_name: str
    case: str
    number: str
    output: str
    basis: str = "4.1.2"
    method: str = "compiled surface paradigm"
    def as_dict(self):
        return asdict(self)

def inflect(stem: str, case: str, number: str, *, script: str = "iast") -> NominalResult:
    """Caller must establish that the stem is a regular masculine a-stem."""
    if case not in ENDINGS or number not in NUMBERS:
        raise ValueError("supported cases: nominative, accusative, vocative; numbers: singular, dual, plural")
    tokens = parse(stem, script)
    if len(tokens) < 2 or tokens[-1] != "a" or tokens[-2] not in CONSONANTS:
        raise ValueError("expected a regular consonant-final a-stem, such as rāma")
    ending = parse(ENDINGS[case][NUMBERS.index(number)])
    return NominalResult(stem, "regular masculine a-stem", case, number,
                         render(tokens[:-1] + ending, script))
