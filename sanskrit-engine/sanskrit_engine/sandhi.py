"""Bounded classical vowel-junction derivation. Each call handles one boundary."""
from dataclasses import dataclass, asdict
from .phonology import parse, render, VOWELS, ALL
from .engine import Proposal
from .rule_scope import VOWEL_SCOPE
from .paribhasha import Decision, VOWEL_PRECEDENCE

FAMILIES = (("a","ā"), ("i","ī"), ("u","ū"), ("ṛ","ṝ"))
LONG = {"a":"ā","ā":"ā","i":"ī","ī":"ī","u":"ū","ū":"ū","ṛ":"ṝ","ṝ":"ṝ"}
IK_YAN = {"i":"y","ī":"y","u":"v","ū":"v","ṛ":"r","ṝ":"r","ḷ":"l"}
GUNA = {"i":("e",),"ī":("e",),"u":("o",),"ū":("o",),"ṛ":("a","r"),"ṝ":("a","r")}
VRDDHI = {"e":"ai","ai":"ai","o":"au","au":"au"}
RULES = {
    "6.1.101": ("अकः सवर्णे दीर्घः", "Homogeneous vowels coalesce into a long vowel."),
    "6.1.87": ("आद्गुणः", "a/ā followed by supported ik vowels takes guṇa."),
    "6.1.88": ("वृद्धिरेचि", "a/ā followed by ec takes vṛddhi."),
    "6.1.78": ("एचोऽयवायावः", "ec vowels become ay/av/āy/āv at an internal junction."),
    "6.1.77": ("इको यणचि", "An ik vowel before a different vowel becomes a semivowel."),
}

@dataclass(frozen=True)
class Step:
    rule: str
    sutra: str
    input: tuple[str, str]
    output: tuple[str, ...]
    supporting_rules: tuple[str, ...] = ()
    precedence: tuple[Decision, ...] = ()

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

def vowel_candidates(a,b,*,boundary):
    """Enumerate all licensed candidates in the supported vowel junction."""
    a,b=tuple(a),tuple(b)
    if boundary not in ("unspecified","internal","external"):raise ValueError("invalid boundary")
    if not a or not b or not set(a+b)<=ALL:raise ValueError("invalid operands")
    x,y=a[-1],b[0]
    if x not in VOWELS or y not in VOWELS or "ḷ" in (x,y):return ()
    # In this bounded junction domain, homogeneous coalescence overrides
    # the broader ik-to-yaṇ proposal. Other conflicts remain unresolved.
    proposals = []
    pos = len(a) - 1
    def propose(rule, replacement):
        proposals.append(Proposal(rule, pos, pos + 2, replacement))
    if x in LONG and y in LONG and LONG[x] == LONG[y]:
        propose("6.1.101", (LONG[x],))
    if x in ("a","ā") and y in GUNA:
        propose("6.1.87", GUNA[y])
    if x in ("a","ā") and y in VRDDHI:
        propose("6.1.88", (VRDDHI[y],))
    context = {"context": "samhita", "following": "ac"}
    if x in IK_YAN and VOWEL_SCOPE.matches("6.1.77", context):
        propose("6.1.77", (IK_YAN[x], y))
    if (boundary == "internal" and x in ("e","o","ai","au")
            and VOWEL_SCOPE.matches("6.1.78", context)):
        glide = {"e":("a","y"),"o":("a","v"),
                 "ai":("ā","y"),"au":("ā","v")}[x]
        propose("6.1.78", glide + (y,))
    return tuple(proposals)

def join(left: str, right: str, *, script: str = "iast",
         protected: bool = False, boundary: str = "unspecified",
         samhita: bool = True) -> Result:
    """Join an explicitly supplied vowel boundary.

    protected=True marks a caller-established exclusion (e.g. pragṛhya).
    The caller supplies phonological context; this function does not infer it.
    """
    return join_tokens(parse(left, script), parse(right, script), left=left,
                       right=right, script=script, protected=protected, boundary=boundary, samhita=samhita)


def join_tokens(a, b, *, left=None, right=None, script="iast",
                protected=False, boundary="unspecified", samhita=True) -> Result:
    """Join explicit phoneme sequences without re-tokenizing their spelling."""
    a, b = tuple(a), tuple(b)
    if not a or not b or any(t not in ALL for t in a + b):
        raise ValueError("nonempty sequences of supported phonemes required")
    if left is None:
        left = render(a, script)
    if right is None:
        right = render(b, script)
    if boundary not in ("unspecified", "internal", "external"):
        raise ValueError("boundary must be unspecified, internal or external")
    if not isinstance(samhita, bool):
        raise ValueError("samhita must be a boolean")
    if not samhita:
        return Result("blocked", left, right, None, (), "Outside the supported saṃhitā context.")
    if protected:
        return Result("blocked", left, right, None, (), "Caller marked boundary protected.")
    x, y = a[-1], b[0]
    if x not in VOWELS or y not in VOWELS:
        return Result("unsupported", left, right, None, (), "Only vowel boundaries are supported.")
    if x == "ḷ" or y == "ḷ":
        return Result("unsupported", left, right, None, (), "ḷ junctions require additional rules and are outside scope.")
    proposals=vowel_candidates(a,b,boundary=boundary)
    winner, decisions = VOWEL_PRECEDENCE.resolve(proposals, len(a)+len(b))
    if winner is None:
        return Result("unsupported", left, right, None, (),
                      "This vowel junction is outside the implemented rule subset.")
    rule, replacement = winner.rule, winner.replacement
    support = ("1.1.51",) if rule == "6.1.87" and y in ("ṛ","ṝ") else ()
    output = render(a[:-1] + replacement + b[1:], script)
    step = Step(rule, RULES[rule][0], (x,y), replacement, support, decisions)
    return Result("applied", left, right, output, (step,), RULES[rule][1])
