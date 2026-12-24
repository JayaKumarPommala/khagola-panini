"""Bounded inflection of caller-declared feminine āp-stems.

This path requires the āp designation. It does not infer it from spelling.
The ordinary āp paradigm excludes pronominal, compound and Vedic exceptions.
"""
from .phonology import parse, render, CONSONANTS
from .nominals import NominalResult, CASES, NUMBERS
from .nominal_derivation import SUP
from .trace import Event
from .tripadi import pause_final_s

def inflect_ap(stem, case, number, *, script="iast"):
    sounds = parse(stem,script)
    if (case not in CASES or number not in NUMBERS or len(sounds)<2
            or sounds[-1] != "ā" or sounds[-2] not in CONSONANTS):
        raise ValueError("expected a caller-declared consonant + āp stem")
    base = render(sounds)
    i = NUMBERS.index(number)
    affix = SUP[case][i]
    trace = []
    def event(rule, operation, before, after):
        trace.append(Event(rule,operation,before,after))
    def pair(ending):
        return base+" + "+ending
    if case == "vocative":
        event("2.3.47","Select first-case ending for address",base,base)
    event("4.1.2","Select "+case+" "+number+" suP",base,pair(affix))
    if case == "vocative" and i == 0:
        out = base[:-1]+"e"
        event("7.3.106","Substitute e for final ā in singular address",base,out)
    elif case == "nominative" and i == 0:
        out = base
        event("6.1.68","Elide the single consonant ending after long ā",pair("s"),out)
    elif case in ("nominative","accusative","vocative") and i == 1:
        out = base[:-1]+"e"
        event("7.1.18","Substitute ī for the dual ending after āp",pair(affix),pair("ī"))
        event("6.1.87","Coalesce ā and ī",base+" + ī",out)
    elif case in ("nominative","accusative","vocative") and i == 2:
        out = base+"s"
        event("1.3.9","Remove the ending's it marker",pair(affix),base+" + as")
        event("6.1.101","Coalesce ā and a",base+" + as",out)
    elif case == "accusative" and i == 0:
        out = base+"m"
        event("6.1.101","Coalesce ā and a",base+" + am",out)
    elif (case == "instrumental" and i == 0) or (case in ("genitive","locative") and i == 1):
        ending = "ā" if i == 0 else "os"
        changed = base[:-1]+"e"
        event("7.3.105","Substitute e before instrumental ā or os",pair(ending),changed+" + "+ending)
        out = base[:-1]+("ayā" if i == 0 else "ayos")
        event("6.1.78","Replace e by ay before a vowel",changed+" + "+ending,out)
    elif case in ("dative","ablative","genitive","locative") and i == 0:
        ending = "e" if case == "dative" else "ām" if case == "locative" else "as"
        event("7.3.113","Add yāṭ before the ṅit ending",pair(affix),base+" + yā + "+ending)
        if case == "locative":
            event("7.3.116","Substitute ām for ṅi",base+" + yā + ṅi",base+" + yā + ām")
        if case == "dative":
            out = base+"yai"
            event("6.1.88","Coalesce ā and e to ai",base+" + yā + e",out)
        else:
            out = base+"y"+("ām" if case == "locative" else "ās")
            event("6.1.101","Coalesce the adjacent long ā vowels",base+" + yā + "+ending,out)
    elif case == "genitive" and i == 2:
        out = base+"nām"
        event("7.1.54","Add nuṭ to genitive plural ām",pair(affix),out)
    else:
        ending = {"bhis":"bhis","bhyām":"bhyām","bhyas":"bhyas","sup":"su"}.get(affix,affix)
        out = base+ending
        event("1.3.9","Remove ending markers where applicable",pair(affix),out)
    if out.endswith("s"):
        r,final = pause_final_s(out)
        event("8.2.66","Replace final s with ru",out,out[:-1]+"ru")
        event("1.3.9","Delete it vowel of ru",out[:-1]+"ru",r)
        event("8.3.15","Replace final r with visarga at pause",r,final)
        out = final
    return NominalResult(stem,"feminine āp-stem",case,number,render(parse(out),script),
                         method="bounded āp derivation",trace=tuple(trace))
