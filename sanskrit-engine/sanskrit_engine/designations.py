"""Limited vowel designations and explicitly licensed grade substitutions."""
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
