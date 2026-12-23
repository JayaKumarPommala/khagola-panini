"""Compile bounded grammatical rewrite tables into the shared scheduler.

A boundary is an explicit token. This compiler currently handles binary
vowel junctions. It does not infer segmentation or grammatical licensing.
"""
from dataclasses import dataclass
from .phonology import parse, render, VOWELS
from .scheduler import Scheduler, Operation
from .rule_scope import VOWEL_SCOPE
from .paribhasha import VOWEL_PRECEDENCE
from .sandhi import LONG, IK_YAN, GUNA, VRDDHI

BOUNDARY = "#"

@dataclass(frozen=True)
class JunctionTable:
    rule: str
    mapping: dict
    internal_only: bool = False
    scope: str = "6.1.72"

    def operation(self):
        def propose(tokens, context):
            if self.internal_only and context.get("boundary") != "internal":
                return
            for i in range(1,len(tokens)-1):
                if tokens[i] != BOUNDARY:
                    continue
                pair = (tokens[i-1],tokens[i+1])
                if pair in self.mapping:
                    yield i-1,i+2,self.mapping[pair]
        return Operation(self.rule,propose,self.scope)

def vowel_tables():
    vowels = tuple(VOWELS)
    homogeneous = {(x,y):(LONG[x],) for x in LONG for y in LONG if LONG[x]==LONG[y]}
    yan = {(x,y):(v,y) for x,v in IK_YAN.items() for y in vowels if y!="ḷ" and x!="ḷ"}
    guna = {(x,y):v for x in ("a","ā") for y,v in GUNA.items()}
    vrddhi = {(x,y):(v,) for x in ("a","ā") for y,v in VRDDHI.items()}
    glide = {"e":("a","y"),"o":("a","v"),"ai":("ā","y"),"au":("ā","v")}
    ec = {(x,y):v+(y,) for x,v in glide.items() for y in vowels if y!="ḷ"}
    return (JunctionTable("6.1.101",homogeneous),JunctionTable("6.1.77",yan,scope="6.1.77"),
            JunctionTable("6.1.87",guna),JunctionTable("6.1.88",vrddhi),
            JunctionTable("6.1.78",ec,True,"6.1.78"))

def vowel_junction(left, right, *, boundary="unspecified", samhita=True, protected=False,
                   script="iast"):
    """Return surface and scheduler trace, or None and an empty trace."""
    if boundary not in ("internal","external","unspecified"):
        raise ValueError("invalid boundary")
    if type(samhita) is not bool or type(protected) is not bool:
        raise ValueError("boolean context required")
    a,b=parse(left,script),parse(right,script)
    if not samhita or protected or a[-1] not in VOWELS or b[0] not in VOWELS:
        return None,()
    if "ḷ" in (a[-1],b[0]):
        return None,()
    scheduler=Scheduler((t.operation() for t in vowel_tables()),
                        grounds=VOWEL_PRECEDENCE.grounds,scopes=VOWEL_SCOPE)
    output, trace=scheduler.run(a+(BOUNDARY,)+b,context={
        "context":"samhita","following":"ac","boundary":boundary})
    if BOUNDARY in output:
        return None,()
    return render(output,script),trace
