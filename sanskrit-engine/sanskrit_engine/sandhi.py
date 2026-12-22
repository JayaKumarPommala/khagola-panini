"""Bounded classical vowel-junction derivation. Each call handles one boundary."""
from dataclasses import dataclass, asdict
from .phonology import parse, render, VOWELS

FAMILIES = (("a","ā"), ("i","ī"), ("u","ū"), ("ṛ","ṝ"))
LONG = {"a":"ā","ā":"ā","i":"ī","ī":"ī","u":"ū","ū":"ū","ṛ":"ṝ","ṝ":"ṝ"}
IK_YAN = {"i":"y","ī":"y","u":"v","ū":"v","ṛ":"r","ṝ":"r","ḷ":"l"}
GUNA = {"i":("e",),"ī":("e",),"u":("o",),"ū":("o",),"ṛ":("a","r"),"ṝ":("a","r")}
VRDDHI = {"e":"ai","ai":"ai","o":"au","au":"au"}
RULES = {
    "6.1.101": ("अकः सवर्णे दीर्घः", "Homogeneous vowels coalesce into a long vowel."),
    "6.1.87": ("आद्गुणः", "a/ā followed by supported ik vowels takes guṇa."),
    "6.1.88": ("वृद्धिरेचि", "a/ā followed by ec takes vṛddhi."),
    "6.1.77": ("इको यणचि", "An ik vowel before a different vowel becomes a semivowel."),
}

@dataclass(frozen=True)
class Step:
    rule: str
    sutra: str
    input: tuple[str, str]
    output: tuple[str, ...]
    supporting_rules: tuple[str, ...] = ()

@dataclass(frozen=True)
class Result:
    status: str
    left: str
    right: str
    output: str | None
    steps: tuple[Step, ...]
    reason: str

    def as_dict(self):
        return asdict(self)

def join(left: str, right: str, *, script: str = "iast",
         protected: bool = False) -> Result:
    """Join an explicitly supplied vowel boundary.

    protected=True marks a caller-established exclusion (e.g. pragṛhya).
    The caller supplies phonological context; this function does not infer it.
    """
    a, b = parse(left, script), parse(right, script)
    if protected:
        return Result("blocked", left, right, None, (), "Caller marked boundary protected.")
    x, y = a[-1], b[0]
    if x not in VOWELS or y not in VOWELS:
        return Result("unsupported", left, right, None, (), "Only vowel boundaries are supported.")
    if x == "ḷ" or y == "ḷ":
        return Result("unsupported", left, right, None, (), "ḷ junctions require additional rules and are outside scope.")
    rule = None
    replacement = ()
    support = ()
    # The savarṇa case takes precedence over the general ik and a/ā cases.
    if x in LONG and y in LONG and LONG[x] == LONG[y]:
        rule, replacement = "6.1.101", (LONG[x],)
    elif x in ("a","ā") and y in GUNA:
        rule, replacement = "6.1.87", GUNA[y]
        if y in ("ṛ","ṝ"):
            support = ("1.1.51",)
    elif x in ("a","ā") and y in VRDDHI:
        rule, replacement = "6.1.88", (VRDDHI[y],)
    elif x in IK_YAN:
        rule, replacement = "6.1.77", (IK_YAN[x], y)
        # ḷ + ḷ has unmodeled homogeneous-vowel behavior.
        if x == y:
            return Result("unsupported", left, right, None, (), "Homogeneous ḷ is outside scope.")
    if rule is None:
        return Result("unsupported", left, right, None, (),
                      "This vowel junction is outside the implemented rule subset.")
    output = render(a[:-1] + replacement + b[1:], script)
    step = Step(rule, RULES[rule][0], (x,y), replacement, support)
    return Result("applied", left, right, output, (step,), RULES[rule][1])
