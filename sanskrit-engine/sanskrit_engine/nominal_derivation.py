"""Bounded suP derivations for regular masculine a-stems."""
from .phonology import render, parse
from .affixes import markers, strip_markers, instruction
from .it_rules import identify
from .augments import attach
from .trace import Event
from .tripadi import pause_final_s
from .natva import apply_natva

SUP = {
    "nominative": ("su","au","jas"),
    "accusative": ("am","auṭ","śas"),
    "vocative": ("su","au","jas"),
    "instrumental": ("ṭā","bhyām","bhis"),
    "dative": ("ṅe","bhyām","bhyas"),
    "ablative": ("ṅasi","bhyām","bhyas"),
    "genitive": ("ṅas","os","ām"),
    "locative": ("ṅi","os","sup"),
}
NUMBERS = ("singular","dual","plural")

def derive(stem: tuple[str, ...], case: str, number: str) -> tuple[str, tuple[Event, ...]]:
    """Return IAST surface and a trace. Caller checks stem eligibility."""
    if not stem or stem[-1] != "a" or case not in SUP or number not in NUMBERS:
        raise ValueError("expected a supported a-stem case")
    base = render(stem)
    affix = SUP[case][NUMBERS.index(number)]
    trace = []
    def event(rule, op, before, after):
        trace.append(Event(rule,op,before,after))
    def pair(a,b):
        return a + " + " + b
    if case == "vocative":
        event("2.3.47","Use first-case endings in address",base,base)
    event("4.1.2",f"Select {case} {number} suP affix",
          base,pair(base,affix))
    # Identify markers before substituting the affix as a whole.
    identification = identify(instruction(affix))
    for decision in identification.decisions:
        if decision.marked:
            event(decision.rule, f"Designate sound at index {decision.index} of {affix} as it",
                  affix,affix)
        elif decision.rule == "1.3.4":
            event(decision.rule,"Retain final vibhakti tusma sound",affix,affix)
    substitutions = {
        "ṭā": ("7.1.12","ina"), "ṅasi": ("7.1.12","āt"),
        "ṅas": ("7.1.12","sya"), "ṅe": ("7.1.13","ya"),
        "bhis": ("7.1.9","ais"),
    }
    if affix in substitutions:
        rule, ending = substitutions[affix]
        event(rule,"Substitute for the identified suP affix",pair(base,affix),
              pair(base,ending))
    else:
        if identification.markers:
            plain = render(strip_markers(affix))
            event("1.3.9","Delete designated it sounds",affix,plain)
        ending = render(strip_markers(affix))
    if case == "vocative" and number == "singular":
        event("2.3.49","Designate the singular address ending as sambuddhi",
              pair(base,ending),pair(base,ending))
        surface = base
        event("6.1.69","Delete the consonant of the sambuddhi ending after short a",
              pair(base,ending),surface)
    elif case == "genitive" and number == "plural":
        event("7.1.54","Prefix nuṭ to genitive plural ām",
              pair(base,ending),pair(base,"nuṭ + " + ending))
        for m in markers("nuṭ"):
            event(m.rule,f"Designate {m.sound} of nuṭ as it","nuṭ","nuṭ")
        augment = render(strip_markers("nuṭ"))
        event("1.3.9","Delete markers of nuṭ","nuṭ",augment)
        placement = attach(parse(ending), instruction("nuṭ"), license_rule="7.1.54")
        ending = render(placement.output)
        event(placement.placement_rule,"Place ṭit nuṭ before the ending",
              augment + " + " + render(parse(ending)[len(placement.payload):]), ending)
        surface = render(stem[:-1] + ("ā",) + parse(ending))
        event("6.4.3","Lengthen the aṅga vowel before nām",
              pair(base,ending),surface)
    elif affix == "am":
        surface = base + "m"
        event("6.1.107","Coalesce stem-final a and the a of am with the former vowel",
              pair(base,ending),surface)
    elif affix in ("au","auṭ"):
        surface = render(stem[:-1] + ("au",))
        event("6.1.88","Replace a + au with au",pair(base,ending),surface)
    elif affix in ("jas","śas"):
        surface = render(stem[:-1] + parse("ās"))
        event("6.1.102","Coalesce a + a of the first two case endings to ā",
              pair(base,ending),surface)
        if affix == "śas":
            new = surface[:-1] + "n"
            event("6.1.103","Replace the s of śas with n in the masculine",
                  surface,new)
            surface = new
    elif ending == "os":
        changed = render(stem[:-1] + ("e",))
        event("7.3.104","Replace final a by e before os",
              pair(base,ending),pair(changed,ending))
        surface = render(stem[:-1] + parse("ayos"))
        event("6.1.78","Replace e by ay before the following vowel",
              pair(changed,ending),surface)
    elif ending == "ina" or ending == "i":
        tail = "na" if ending == "ina" else ""
        surface = render(stem[:-1] + parse("e" + tail))
        event("6.1.87","Coalesce a + i to e",pair(base,ending),surface)
    elif ending == "ais":
        surface = render(stem[:-1] + parse("ais"))
        event("6.1.88","Coalesce a + ai to ai",pair(base,ending),surface)
    elif ending == "āt":
        surface = render(stem[:-1] + parse("āt"))
        event("6.1.101","Coalesce a + ā to ā",pair(base,ending),surface)
    elif ending in ("ya","bhyām"):
        changed = render(stem[:-1] + ("ā",))
        surface = changed + ending
        event("7.3.102","Lengthen final a before yañ-initial suP",
              pair(base,ending),surface)
    elif (affix == "bhyas" and number == "plural") or affix == "sup":
        changed = render(stem[:-1] + ("e",))
        surface = changed + ending
        event("7.3.103","Replace final a by e before jhal-initial plural suP",
              pair(base,ending),surface)
        if affix == "sup":
            new = surface[:-2] + "ṣu"
            event("8.3.59","Retroflex the affixal s after qualified e",surface,new)
            surface = new
    else:
        surface = base + ending
    # Supported stems are explicitly licensed by the public nominal API.
    sounds, natva_steps = apply_natva(parse(surface), same_pada=True)
    for step in natva_steps:
        event(step.rule, "Block pada-final ṇatva" if step.blocked else
              "Apply same-pada ṇatva across permitted sounds",
              render(step.before), render(step.after))
    surface = render(sounds)
    event("1.4.14","Assign pada status to the suP-ending expression",
          surface,surface)
    if surface.endswith("s"):
        ru = surface[:-1] + "ru"
        r, final = pause_final_s(surface)
        event("8.2.66","Replace pada-final s with ru",surface,ru)
        event("1.3.2","Designate the nasalized u of ru as it",ru,ru)
        event("1.3.9","Delete the it vowel",ru,r)
        event("8.3.15","At pause, replace final r with visarga",r,final)
        surface = final
    return surface,tuple(trace)
