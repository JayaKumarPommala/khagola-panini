"""Limited vowel designations and explicitly licensed grade substitutions."""
from dataclasses import dataclass
from .phonology import VOWELS

def designation(sound: str) -> tuple[str, ...]:
    """Classify an unaccented, non-pluta vowel in the implemented inventory."""
    if sound not in VOWELS:
        raise ValueError("expected one supported vowel")
    from .grammar_vm import core_grammar
    output, _ = core_grammar().run((sound,), context={"domain": "designation"})
    if output == (sound,):
        return ()
    return (output[0].removeprefix("designation:"),)


def grade(sound: str, operation: str, *, licensed: bool = False) -> tuple[str, ...]:
    """Apply a caller-licensed guṇa/vṛddhi operation to an ik vowel.

    Licensing is external. This function does not decide whether a rule
    prescribes strengthening in a derivation.
    """
    if not licensed:
        raise ValueError("an independently licensed grade operation is required")
    tables = {
        "guna": {"i":("e",),"ī":("e",),"u":("o",),"ū":("o",),
                 "ṛ":("a","r"),"ṝ":("a","r")},
        "vrddhi": {"i":("ai",),"ī":("ai",),"u":("au",),"ū":("au",),
                   "ṛ":("ā","r"),"ṝ":("ā","r")},
    }
    if operation not in tables or sound not in tables[operation]:
        raise ValueError("unsupported grade operation or target")
    return tables[operation][sound]


@dataclass(frozen=True)
class GradeDecision:
    status: str
    output: tuple[str, ...]
    rule: str
    license_rule: str
    blocking_markers: tuple


def grade_before(sound, operation, suffix, *, license_rule, target=None,
                 root_lopa_before_ardhadhatuka=False):
    """Apply an independently licensed grade with the supported blocking rules.

    The caller establishes the suffix class and any root deletion.
    Target identifies an exceptional root or augment as a (kind, name) pair.
    """
    from .it_rules import identify
    from .tripadi import rule_key
    if suffix.kind != "pratyaya":
        raise ValueError("a typed suffix is required")
    if type(root_lopa_before_ardhadhatuka) is not bool:
        raise ValueError("explicit boolean root deletion context required")
    if target is not None and (not isinstance(target, tuple) or len(target) != 2
            or target[0] not in ("dhatu","agama") or not isinstance(target[1], str)):
        raise ValueError("target must identify a root or augment")
    rule_key(license_rule)
    graded = grade(sound, operation, licensed=True)
    blocking = tuple(m for m in identify(suffix).markers if m.sound in ("k","g","ṅ"))
    block = None
    if root_lopa_before_ardhadhatuka:
        block = "1.1.4"
    elif target in (("dhatu","dīdhī"),("dhatu","vevī"),("agama","iṭ")):
        block = "1.1.6"
    elif blocking:
        block = "1.1.5"
    if block:
        return GradeDecision("blocked", (sound,), block, license_rule, blocking)
    return GradeDecision("applied", graded, license_rule, license_rule, blocking)
