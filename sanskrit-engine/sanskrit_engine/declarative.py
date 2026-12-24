"""Public bounded vowel-junction adapter for the declarative grammar."""
from .phonology import parse, render, VOWELS
from .grammar_vm import core_grammar

BOUNDARY = "#"


def vowel_junction(left, right, *, boundary="unspecified", samhita=True, protected=False,
                   script="iast"):
    """Return surface and scheduler trace, or None and an empty trace."""
    if boundary not in ("internal", "external", "unspecified"):
        raise ValueError("invalid boundary")
    if type(samhita) is not bool or type(protected) is not bool:
        raise ValueError("boolean context required")
    a, b = parse(left, script), parse(right, script)
    if not samhita or protected or a[-1] not in VOWELS or b[0] not in VOWELS:
        return None, ()
    if "ḷ" in (a[-1], b[0]):
        return None, ()
    output, trace = core_grammar().run(a + (BOUNDARY,) + b, context={
        "domain": "vowel", "context": "samhita", "following": "ac", "boundary": boundary})
    if BOUNDARY in output:
        return None, ()
    return render(output, script), trace
