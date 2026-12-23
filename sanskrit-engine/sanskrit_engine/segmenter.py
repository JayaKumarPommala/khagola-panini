"""Bounded lexical segmentation using the implemented external sandhi rules.

Results retain lexical ambiguity. Search is exhaustive only within the supplied
lexicon, supported junctions and explicit word/state limits.
"""
from dataclasses import dataclass
from .phonology import parse, render, VOWELS
from .sandhi import join_tokens
from .stop_sandhi import join_stops, PLACE
from .lexicon import Analysis

@dataclass(frozen=True)
class Segmentation:
    words: tuple[tuple[Analysis, ...], ...]
    rules: tuple[tuple[str, ...], ...]

def segment(surface, lexicon, *, script="iast", max_words=3, max_states=10000):
    if max_words < 1 or max_states < 1:
        raise ValueError("positive search limits required")
    target = parse(surface,script)
    forms = tuple(lexicon._forms.items())
    pending = [((),(),())]
    found, explored = [], 0
    while pending:
        tokens, words, rules = pending.pop()
        if len(words) >= max_words:
            continue
        for form, analyses in forms:
            if not tokens:
                combined, used = form, ()
            elif tokens[-1] in VOWELS and form[0] in VOWELS:
                result = join_tokens(tokens,form,boundary="external")
                if result.output is None:
                    continue
                combined = parse(result.output)
                used = tuple(s.rule for s in result.steps)
            elif tokens[-1] in PLACE:
                result = join_stops(render(tokens),render(form),pada_boundary=True,samhita=True)
                if result.output is None:
                    continue
                combined = parse(result.output)
                used = tuple(e.rule for e in result.trace)
            elif tokens[-1] in VOWELS and form[0] not in VOWELS:
                combined, used = tokens+form, ()
            else:
                continue
            explored += 1
            if explored > max_states:
                raise OverflowError("segmentation state limit exceeded")
            new_words, new_rules = words+(tuple(analyses),), rules+(used,)
            if combined == target:
                found.append(Segmentation(new_words,new_rules))
            # Only the last phoneme can change at the next supported junction.
            stable = combined[:-1]
            if len(combined) <= len(target)+1 and target[:len(stable)] == stable:
                pending.append((combined,new_words,new_rules))
    return tuple(found)
