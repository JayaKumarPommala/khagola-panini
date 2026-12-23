"""Finite lexicon analysis by inverting the implemented derivations.

Lexical class is supplied explicitly. This preserves homographic analyses
and does not guess unknown stems or roots.
"""
from dataclasses import dataclass
from .registry import FeatureBundle
from .phonology import parse, render
from .nominals import inflect, CASES, NUMBERS
from .neuter import inflect_neuter
from .feminine import inflect_ap
from .verbs import conjugate, AFFIX_ENDINGS

@dataclass(frozen=True)
class Lexeme:
    lemma: str
    paradigm: str
    source: str

@dataclass(frozen=True)
class Analysis:
    lexeme: Lexeme
    surface: str
    features: FeatureBundle
    trace: tuple

class Lexicon:
    def __init__(self, lexemes):
        self._forms = {}
        for lex in lexemes:
            if not lex.source.strip():
                raise ValueError("lexical source required")
            if lex.paradigm == "class1-parasmaipada-lat":
                for person in AFFIX_ENDINGS:
                    for number in NUMBERS:
                        result = conjugate(lex.lemma,person,number)
                        self._add(Analysis(lex,result.output,
                            FeatureBundle(person=person,number=number,tense="laṭ",
                                          pada="parasmaipada"),result.trace))
            else:
                paths = {
                    "masculine-a": (inflect,"masculine"),
                    "neuter-a": (inflect_neuter,"neuter"),
                    "feminine-ap": (inflect_ap,"feminine"),
                }
                if lex.paradigm not in paths:
                    raise ValueError("unknown paradigm: " + lex.paradigm)
                fn,gender = paths[lex.paradigm]
                for case in CASES:
                    for number in NUMBERS:
                        result = fn(lex.lemma,case,number)
                        self._add(Analysis(lex,result.output,
                            FeatureBundle(case=case,number=number,gender=gender),result.trace))

    def _add(self, analysis):
        key = parse(analysis.surface)
        group = self._forms.setdefault(key,[])
        if analysis not in group:
            group.append(analysis)

    def analyze(self, surface, *, script="iast"):
        return tuple(self._forms.get(parse(surface,script),()))
