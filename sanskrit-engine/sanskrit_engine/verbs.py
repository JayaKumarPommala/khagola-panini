"""Present active surface paradigms for a small set of regular class-1 roots."""
from dataclasses import dataclass, asdict
from .phonology import parse, render
from .nominals import NUMBERS

ROOTS = frozenset(("paṭh","likh","vad","cal"))
# Sanskrit grammatical person names correspond to third, second, first.
ENDINGS = {
    "prathama": ("ati","ataḥ","anti"),
    "madhyama": ("asi","athaḥ","atha"),
    "uttama": ("āmi","āvaḥ","āmaḥ"),
}

@dataclass(frozen=True)
class VerbResult:
    root: str
    person: str
    number: str
    output: str
    tense: str = "laṭ"
    method: str = "compiled surface paradigm"
    basis: tuple[str, ...] = ("3.1.68","3.4.78")
    def as_dict(self):
        return asdict(self)

def conjugate(root: str, person: str, number: str, *,
              script: str = "iast") -> VerbResult:
    sounds = parse(root, script)
    if render(sounds, "iast") not in ROOTS:
        raise ValueError("root outside supported regular class: " + ", ".join(sorted(ROOTS)))
    if person not in ENDINGS or number not in NUMBERS:
        raise ValueError("unknown person or number")
    ending = parse(ENDINGS[person][NUMBERS.index(number)])
    return VerbResult(root, person, number, render(sounds + ending, script))
