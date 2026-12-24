"""Bounded neuter a-stem inflection.

The caller explicitly selects this paradigm. Oblique forms reuse the
regular a-stem machinery; nominative, accusative and address have a separate
neuter path. This is not a general neuter-stem derivation.
"""
from .nominals import NominalResult, CASES, NUMBERS
from .nominal_derivation import derive
from .phonology import parse, render, CONSONANTS
from .trace import Event
from .natva import apply_natva
from .affixes import instruction
from .augments import attach

def inflect_neuter(stem, case, number, *, script="iast"):
    sounds = parse(stem,script)
    if (case not in CASES or number not in NUMBERS or len(sounds)<2
        or sounds[-1] != "a" or sounds[-2] not in CONSONANTS):
        raise ValueError("expected consonant-final a-stem and valid case/number")
    base = render(sounds)
    if case in ("nominative","accusative","vocative"):
        trace = [Event("4.1.2","Select case and number ending",base,base+" + "+
                       ({"nominative":("su","au","jas"),"accusative":("am","auṭ","śas"),
                         "vocative":("su","au","jas")}[case][NUMBERS.index(number)]))]
        if number == "singular":
            if case == "vocative":
                out = base
                trace.append(Event("2.3.47","Use first-case address ending",base,base))
                trace.append(Event("6.1.69","Delete consonant after short a",base+" + "+("su" if case == "nominative" else "am"),out))
            else:
                out = base+"m"
                trace.append(Event("7.1.24","Use am after neuter a-stem",base+" + su",out))
        elif number == "dual":
            out = render(sounds[:-1]+("e",))
            trace.append(Event("7.1.19","Substitute śī for dual ending",base+" + au",base+" + ī"))
            trace.append(Event("6.1.87","Coalesce a and ī",base+" + ī",out))
        else:
            trace.append(Event("7.1.20","Substitute śi for plural ending",base+" + jas",base+" + i"))
            placement = attach(sounds, instruction("num"), license_rule="7.1.72")
            augmented = render(placement.output)
            vowel = placement.position - 1
            out = render(placement.output[:vowel] + ("ā",) +
                         placement.output[vowel+1:] + ("i",))
            trace.append(Event("7.1.72","Add num to the neuter stem",base+" + i",base+" + num + i"))
            trace.append(Event(placement.placement_rule,"Place mit num after the final vowel",
                               base+" + num",augmented))
            trace.append(Event("6.4.8","Lengthen vowel before n in strong form",augmented+" + i",out))
        adjusted, steps = apply_natva(parse(out),same_pada=True)
        for s in steps:
            trace.append(Event(s.rule,"Block ṇatva" if s.blocked else "Apply ṇatva",
                               render(s.before),render(s.after)))
        out = render(adjusted)
        trace = tuple(trace)
    else:
        out,trace = derive(sounds,case,number)
    return NominalResult(stem,"regular neuter a-stem",case,number,
                         render(parse(out),script),method="bounded neuter a-stem derivation",
                         trace=trace)
