"""Traced present-active derivation for four regular class-1 roots."""
from dataclasses import dataclass, asdict
from .phonology import parse, render
from .nominals import NUMBERS
from .affixes import markers, strip_markers, instruction
from .trace import Event
from .tripadi import pause_final_s
from .sandhi import join
from .designations import grade_before

ROOTS = frozenset(("paṭh","likh","vad","cal","bhū","nī","ji"))
# The nine parasmaipada substitutes in 3.4.78, ordered by number.
AFFIX_ENDINGS = {
    "prathama": ("tip","tas","jhi"),
    "madhyama": ("sip","thas","tha"),
    "uttama": ("mip","vas","mas"),
}

@dataclass(frozen=True)
class VerbResult:
    root: str
    person: str
    number: str
    output: str
    trace: tuple[Event, ...]
    tense: str = "laṭ"
    pada: str = "parasmaipada"
    method: str = "bounded affix derivation"
    def as_dict(self):
        return asdict(self)

def conjugate(root: str, person: str, number: str, *,
              script: str = "iast") -> VerbResult:
    sounds = parse(root, script)
    if render(sounds, "iast") not in ROOTS:
        raise ValueError("root outside supported regular class: " + ", ".join(sorted(ROOTS)))
    if person not in AFFIX_ENDINGS or number not in NUMBERS:
        raise ValueError("unknown person or number")
    stem = render(sounds, "iast")
    ending_name = AFFIX_ENDINGS[person][NUMBERS.index(number)]
    trace = []
    def event(rule, operation, before, after):
        trace.append(Event(rule,operation,before,after))
    def form(theme, ending):
        return " + ".join(x for x in (stem,theme,ending) if x)

    event("3.4.78","Select parasmaipada tiṅ substitute for laṭ",
          stem + " + laṭ",stem + " + " + ending_name)
    event("3.1.68","Insert śap in the agent construction",
          stem + " + " + ending_name,form("śap",ending_name))
    theme, ending = "śap", ending_name
    for name in (theme, ending_name):
        found = markers(name)
        for m in found:
            event(m.rule,f"Designate {m.sound} at index {m.index} of {name} as it",
                  name,name)
        if found:
            plain = render(strip_markers(name))
            event("1.3.9","Delete designated it sounds",name,plain)
    theme = render(strip_markers(theme))
    ending = render(strip_markers(ending_name))
    # Only these roots are licensed for this bounded guṇa path.
    if stem in ("bhū", "nī", "ji"):
        event("3.4.113","Designate śap as sārvadhātuka",
              form(theme,ending),form(theme,ending))
        original = stem
        decision = grade_before(sounds[-1], "guna", instruction("śap"),
                                license_rule="7.3.84")
        if decision.status != "applied":
            raise RuntimeError("unexpected grade block in supported root")
        graded = sounds[:-1] + decision.output
        stem = render(graded)
        event("7.3.84","Substitute guṇa for the root-final ik vowel before śap",
              " + ".join((original,theme,ending)),form(theme,ending))
        graded_stem = stem
        junction = join(stem, theme, boundary="internal")
        if junction.status != "applied" or junction.steps[0].rule != "6.1.78":
            raise RuntimeError("expected internal ec substitution")
        stem = junction.output[:-len(theme)]
        event("6.1.78","Substitute ay or av before thematic a",
              " + ".join((graded_stem,theme,ending)),form(theme,ending))
    if ending_name == "jhi":
        event("7.1.3","Replace affixal jh with ant",form(theme,ending),
              form(theme,"anti"))
        ending = "anti"
        event("6.1.97","Coalesce adjacent non-pada a vowels to a",
              form(theme,ending),stem + ending)
        theme = ""
    elif ending_name in ("mip","vas","mas"):
        event("7.3.101","Lengthen thematic a before the yañ-initial ending",
              form(theme,ending),form("ā",ending))
        theme = "ā"
    surface = stem + theme + ending
    if surface.endswith("s"):
        rform, final = pause_final_s(surface)
        event("8.2.66","Replace pada-final s with ru",surface,
              surface[:-1] + "ru")
        event("1.3.2","Designate the nasalized u of ru as it",
              surface[:-1] + "ru",surface[:-1] + "ru")
        event("1.3.9","Delete the it vowel of ru",surface[:-1] + "ru",rform)
        event("8.3.15","At pause, replace final r with visarga",rform,final)
        surface = final
    return VerbResult(root,person,number,render(parse(surface),script),tuple(trace))
