"""Declarative, bounded rewrite compiler. Source licensing remains explicit.

Patterns operate on phoneme or explicitly tagged tokens. A rule can replace a
subspan of its match, including an insertion point. No source rule is inferred
from its number or text.
"""
from dataclasses import dataclass
from functools import lru_cache
from importlib.resources import files
import json

from .scheduler import Operation, Scheduler
from .paribhasha import Ground
from .rule_scope import VOWEL_SCOPE


class MissingContext(ValueError):
    """A matching rule needs a context value that was not supplied."""


@dataclass(frozen=True)
class Rule:
    id: str
    pattern: tuple
    focus: tuple
    emit: tuple
    when: tuple
    relations: tuple
    scope: str | None
    optional: bool


def compile_grammar(document, *, source_ids, scopes=None):
    """Validate a grammar document and compile it into a scheduler."""
    classes = {k: frozenset(v) for k, v in document["classes"].items()}
    transforms = document["transforms"]
    rules = []
    seen = set()
    for item in document["rules"]:
        rid = item["id"]
        if rid not in source_ids or rid in seen:
            raise ValueError(f"unknown or duplicate source rule {rid}")
        seen.add(rid)
        pattern = tuple(item["pattern"])
        if not pattern or any(not isinstance(p, str) or
                (p.startswith("@") and p[1:] not in classes) for p in pattern):
            raise ValueError(f"invalid pattern in {rid}")
        focus = tuple(item.get("focus", (0, len(pattern))))
        if (len(focus) != 2 or any(type(i) is not int for i in focus)
                or not 0 <= focus[0] <= focus[1] <= len(pattern)):
            raise ValueError(f"invalid focus in {rid}")
        emit = tuple(item["emit"])
        for e in emit:
            if isinstance(e, str):
                continue
            if not isinstance(e, dict) or set(e) - {"ref", "transform"}:
                raise ValueError(f"invalid emission in {rid}")
            if type(e.get("ref")) is not int or not 0 <= e["ref"] < len(pattern):
                raise ValueError(f"invalid reference in {rid}")
            if "transform" in e and e["transform"] not in transforms:
                raise ValueError(f"unknown transform in {rid}")
        relations = tuple(item.get("relations", ()))
        for rel in relations:
            if (rel["kind"] != "same_class" or rel["class"] not in transforms
                    or any(type(i) is not int or not 0 <= i < len(pattern)
                           for i in (rel["left"], rel["right"]))):
                raise ValueError(f"invalid relation in {rid}")
        rules.append(Rule(rid, pattern, focus, emit,
                          tuple(item.get("when", {}).items()), relations,
                          item.get("scope"), bool(item.get("optional", False))))

    grounds = []
    for g in document.get("grounds", ()):
        if (g["winner"] not in seen or g["loser"] not in seen
                or g["source"] not in source_ids or not g["explanation"].strip()):
            raise ValueError("invalid precedence ground")
        grounds.append(Ground(**g))

    def operation(rule):
        def propose(tokens, context):
            n = len(rule.pattern)
            for pos in range(len(tokens) - n + 1):
                match = tokens[pos:pos+n]
                if not all((t in classes[p[1:]] if p.startswith("@") else t == p)
                           for p, t in zip(rule.pattern, match)):
                    continue
                # A relation names a class of family identifiers, supplied as
                # a transform mapping from each token to its family.
                if not all(match[r["left"]] in transforms[r["class"]]
                           and match[r["right"]] in transforms[r["class"]]
                           and transforms[r["class"]][match[r["left"]]] ==
                               transforms[r["class"]][match[r["right"]]]
                           for r in rule.relations):
                    continue
                if any(k in context and (type(context[k]) is not type(v)
                        or context[k] != v) for k, v in rule.when):
                    continue
                missing = [k for k, _ in rule.when if k not in context]
                if missing:
                    raise MissingContext(f"{rule.id}: {', '.join(missing)}")
                out = []
                for e in rule.emit:
                    if isinstance(e, str):
                        out.append(e)
                    else:
                        token = match[e["ref"]]
                        if "transform" in e:
                            mapping = transforms[e["transform"]]
                            if token not in mapping:
                                raise ValueError(f"{rule.id}: no transform for {token}")
                            value = mapping[token]
                            out.extend([value] if isinstance(value, str) else value)
                        else:
                            out.append(token)
                start, stop = rule.focus
                yield pos + start, pos + stop, tuple(out)
        return Operation(rule.id, propose, rule.scope, rule.optional)
    return Scheduler((operation(r) for r in rules), grounds=grounds, scopes=scopes)


@lru_cache(maxsize=1)
def core_grammar():
    from .catalogue import load
    document = json.loads(files("sanskrit_engine").joinpath("data/rules_core.json").read_text())
    return compile_grammar(document, source_ids={s.id for s in load()}, scopes=VOWEL_SCOPE)


def main():
    from .catalogue import VERSION, SHA256
    doc = json.loads(files("sanskrit_engine").joinpath("data/rules_core.json").read_text())
    core_grammar()  # validate the bundled definitions before reporting them
    print(json.dumps({"source_version": VERSION, "source_sha256": SHA256,
                      "compiled_rules": [r["id"] for r in doc["rules"]],
                      "scope": "bounded supplied-context rewrites, deletion and designations"},
                     ensure_ascii=False, indent=2))


if __name__ == "__main__":
    main()
