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
    initial = a + ("#",) + b
    rewritten, applied = core_grammar().run(initial, context={
        "domain":"stop", "pada_boundary":pada_boundary, "samhita":samhita})

    def display(tokens):
        boundary_index = tokens.index("#")
        left_part = render(tokens[:boundary_index],script)
        right_part = render(tokens[boundary_index+1:],script)
        return left_part+" + "+right_part

    descriptions = {
        "8.2.39":"Replace pada-final stop with corresponding jaś",
        "8.4.40":"Assimilate dental stop to palatal place",
        "8.4.55":"Replace stop with corresponding car before khar",
    }
    trace = tuple(Event(event.proposal.rule,descriptions[event.proposal.rule],
                        display(event.before),display(event.after))
                  for event in applied)
    out = render(rewritten[:rewritten.index("#")] + rewritten[rewritten.index("#")+1:],script)
    return StopResult("applied",out,trace,"Bounded external stop junction")
