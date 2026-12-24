"""Bounded external stop sandhi at an explicitly supplied pada boundary.

Supports final velar, dental, retroflex and labial stops before vowels or
stops, including dental-to-palatal assimilation. Cross-boundary retroflexion, pause,
exceptions and non-stop finals are deliberately excluded.
"""
from dataclasses import dataclass
from .phonology import parse, render, VOWELS
from .trace import Event

ROWS = (
    ("k","kh","g","gh"), ("ṭ","ṭh","ḍ","ḍh"),
    ("t","th","d","dh"), ("p","ph","b","bh"),
)
PLACE = {s:i for i,row in enumerate(ROWS) for s in row}
PALATAL = ("c","ch","j","jh")
VOICED = frozenset(("g","gh","ḍ","ḍh","d","dh","b","bh","j","jh"))

@dataclass(frozen=True)
class StopResult:
    status: str
    output: str | None
    trace: tuple[Event, ...]
    reason: str

def join_stops(left, right, *, pada_boundary=False, samhita=False, script="iast"):
    if type(pada_boundary) is not bool or type(samhita) is not bool:
        raise ValueError("boundary and samhita flags must be boolean")
    a,b = parse(left,script),parse(right,script)
    if not pada_boundary or not samhita:
        return StopResult("blocked",None,(),"Explicit pada and saṃhitā context required")
    x,y = a[-1],b[0]
    if x not in PLACE or (y not in VOWELS and y not in PLACE and y not in PALATAL):
        return StopResult("unsupported",None,(),"Only licensed stop boundaries supported")
    if y in PLACE and {PLACE[x],PLACE[y]} == {1,2}:
        return StopResult("unsupported",None,(),"Dental-retroflex assimilation required")
    if y in PALATAL and PLACE[x] != 2:
        return StopResult("unsupported",None,(),"Only dental-to-palatal assimilation supported")
    from .grammar_vm import core_grammar
    before = render(a,script)+" + "+render(b,script)
    rewritten, applied = core_grammar().run(a+("#",)+b, context={
        "domain":"stop", "pada_boundary":pada_boundary, "samhita":samhita})
    voiced = rewritten[len(a)-1]
    intermediate = render(rewritten[:len(a)]+rewritten[len(a)+1:],script)
    trace = []
    if applied:
        trace.append(Event("8.2.39","Replace pada-final stop with corresponding jaś",before,intermediate))
    final = voiced
    if y in PALATAL:
        final = "j"
        after = render(a[:-1]+(final,),script)+" + "+render(b,script)
        trace.append(Event("8.4.40","Assimilate dental stop to palatal place",intermediate,after))
        intermediate = after
    if (y in PLACE or y in PALATAL) and y not in VOICED:
        final = "c" if y in PALATAL else ROWS[PLACE[x]][0]
        trace.append(Event("8.4.55","Replace stop with corresponding car before khar",
                           intermediate,render(a[:-1]+(final,),script)+" + "+render(b,script)))
    out = render(a[:-1]+(final,)+b,script)
    return StopResult("applied",out,tuple(trace),"Bounded external stop junction")
