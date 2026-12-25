"""Optional Vidyut derivations, kept separate from native rule execution.

Inputs are explicit SLP1 grammatical requests. Only the backend's actual
Aṣṭādhyāyī steps can satisfy a rule query. No canned derivations are returned.
"""
from copy import deepcopy
from dataclasses import dataclass
from functools import lru_cache
from importlib.metadata import PackageNotFoundError, version
from importlib.resources import files
import argparse
import hashlib
import json
import re
import unicodedata

BACKEND_VERSION = "0.4.0"
DATA_FILE = "reference_witnesses.json"
CATALOGUE_FILE = "reference_rules.tsv"
BACKEND_SOURCE = "https://github.com/ambuda-org/vidyut/tree/py-0.4.0/vidyut-prakriya"
SLP1 = re.compile(r"[aAiIuUfFxXeEoOMHkKgGNcCjJYwWqQRtTdDnpPbBmyrlvSzshL]+")
UPADESA = re.compile(r"[aAiIuUfFxXeEoOMHkKgGNcCjJYwWqQRtTdDnpPbBmyrlvSzshL~\\^]+")
ROOT_FIELDS = {"root", "gana", "root_id", "antargana", "prefixes", "sanadi"}
NOMINAL_FIELDS = {"stem", "nyap"}
FIELDS = {
    "tinanta": (ROOT_FIELDS, {"prayoga", "lakara", "purusha", "vacana"}),
    "krdanta": (ROOT_FIELDS, {"krt"}),
    "dhatu": (ROOT_FIELDS, set()),
    "subanta": (NOMINAL_FIELDS, {"linga", "vibhakti", "vacana"}),
    "taddhitanta": (NOMINAL_FIELDS, {"taddhita"}),
}


@dataclass(frozen=True)
class Step:
    source: str
    rule: str
    terms: tuple[str, ...]


@dataclass(frozen=True)
class Derivation:
    text: str
    steps: tuple[Step, ...]

    @property
    def fingerprint(self):
        payload = [self.text, [[s.source, s.rule, list(s.terms)] for s in self.steps]]
        return hashlib.sha256(json.dumps(payload, separators=(",", ":"),
                                         ensure_ascii=True).encode()).hexdigest()

    @property
    def ashtadhyayi_rules(self):
        return frozenset(s.rule for s in self.steps if s.source == "Ashtadhyayi")


def _backend():
    try:
        actual = version("vidyut")
    except PackageNotFoundError as exc:
        raise RuntimeError("Reference backend not installed; pip install '.[reference]'") from exc
    if actual != BACKEND_VERSION:
        raise RuntimeError(f"Reference backend requires vidyut=={BACKEND_VERSION}, got {actual}")
    from vidyut import prakriya
    return prakriya


def _enum(p, name, value):
    cls = getattr(p, name)
    for member in cls.choices():
        if member.name == value:
            return member
    raise ValueError(f"invalid {name}: {value!r}")


def _word(value, pattern=SLP1):
    if not isinstance(value, str) or not pattern.fullmatch(value):
        raise ValueError(f"invalid SLP1 input: {value!r}")
    return value


def _string_list(req, key):
    items = req.get(key, [])
    if not isinstance(items, (list, tuple)) or not all(isinstance(x, str) for x in items):
        raise ValueError(f"{key} must be a string list")
    return items


def _argument(p, req):
    if not isinstance(req, dict) or not isinstance(req.get("kind"), str) or req.get("kind") not in FIELDS:
        raise ValueError("request requires a supported kind")
    kind = req["kind"]
    base_fields, extra = FIELDS[kind]
    required = {"kind"} | extra | ({"root", "gana"} if base_fields == ROOT_FIELDS else {"stem"})
    if required - req.keys() or req.keys() - (base_fields | extra | {"kind"}):
        raise ValueError(f"invalid fields for {kind}")
    if base_fields == ROOT_FIELDS:
        # root_id is provenance, not an alternative selector. The fully specified
        # aupadeśika, gaṇa and antargaṇa are always passed to the backend.
        if "root_id" in req and not re.fullmatch(r"\d{2}\.\d{4}", str(req["root_id"])):
            raise ValueError("invalid Dhātupāṭha identifier")
        d = p.Dhatu.mula(_word(req["root"], UPADESA), _enum(p, "Gana", req["gana"]),
                         antargana=_enum(p, "Antargana", req["antargana"]) if "antargana" in req else None,
                         prefixes=[_word(x) for x in _string_list(req, "prefixes")],
                         sanadi=[_enum(p, "Sanadi", x) for x in _string_list(req, "sanadi")])
        if kind == "dhatu":
            return d
        if kind == "krdanta":
            return p.Pratipadika.krdanta(d, _enum(p, "Krt", req["krt"]))
        return p.Pada.Tinanta(d, _enum(p, "Prayoga", req["prayoga"]), _enum(p, "Lakara", req["lakara"]),
                            _enum(p, "Purusha", req["purusha"]), _enum(p, "Vacana", req["vacana"]))
    nyap = req.get("nyap", False)
    if not isinstance(nyap, bool):
        raise ValueError("nyap must be boolean")
    stem = _word(req["stem"])
    base = p.Pratipadika.nyap(stem) if nyap else p.Pratipadika.basic(stem)
    if kind == "taddhitanta":
        return p.Pratipadika.taddhitanta(base, _enum(p, "Taddhita", req["taddhita"]))
    return p.Pada.Subanta(base, _enum(p, "Linga", req["linga"]),
                         _enum(p, "Vibhakti", req["vibhakti"]), _enum(p, "Vacana", req["vacana"]))


class ReferenceEngine:
    """Explicit opt-in to the pinned backend; does not change native dispatch."""

    def __init__(self, rust_executable=None, current_rust_executable=None):
        self._rust_executable = rust_executable
        self._rust = None
        self._current_rust_executable = current_rust_executable
        self._rust_current = None
        self._p = _backend()
        self._engine = self._p.Vyakarana(log_steps=True, is_chandasi=False,
                                         use_svaras=False, nlp_mode=False)

    def derive(self, request):
        from .rust_reference import RustReplay, is_rust_request, is_current_rust_request, check_request
        if is_rust_request(request):
            check_request(request)
            if is_current_rust_request(request):
                if self._rust_current is None:
                    self._rust_current = RustReplay(self._current_rust_executable, current=True)
                return self._rust_current.derive(request)
            if self._rust is None:
                self._rust = RustReplay(self._rust_executable)
            return self._rust.derive(request)
        arg = _argument(self._p, request)
        return tuple(Derivation(x.text, tuple(Step(s.source.name, s.code, tuple(s.result))
                                              for s in x.history))
                     for x in self._engine.derive(arg))

    def close(self):
        if self._rust is not None:
            self._rust.close()
            self._rust = None
        if self._rust_current is not None:
            self._rust_current.close()
            self._rust_current = None

    def __enter__(self):
        return self

    def __exit__(self, *_):
        self.close()

    def derive_for_rule(self, rule_id, request=None):
        """Run a full derivation; return only branches that actually report rule_id.

        Default request is a stored witness input, not a precomputed output.
        Explicit requests can also return an empty tuple if the rule is absent.
        """
        from .catalogue import load
        if rule_id not in {s.id for s in load()}:
            raise KeyError(rule_id)
        if request is None:
            cases, rules = witness_data()
            request = cases[rules[rule_id]["case_id"]]
        return tuple(d for d in self.derive(request) if rule_id in d.ashtadhyayi_rules)


def _normalized(text):
    # Ignore layout characters only. Orthographic variants are handled by
    # the separate explicit per-ID source_alignment gate.
    return re.sub(r"\s+|[\u200c\u200d]", "", unicodedata.normalize("NFC", text))


@lru_cache(maxsize=1)
def _collated_pairs():
    """Explicit per-ID reviewed orthographic pairs; never fuzzy normalization."""
    import csv
    resource = files("sanskrit_engine").joinpath("data/source_collation.tsv")
    with resource.open(encoding="utf-8", newline="") as f:
        rows = list(csv.DictReader(f, delimiter="\t"))
    pairs = {r["rule_id"]:r for r in rows}
    if len(pairs) != len(rows) or any(
            not r["reason"] or r["catalogue_slp1"] == r["upstream_slp1"]
            for r in rows):
        raise ValueError("invalid reviewed source collation")
    return pairs


def source_alignment(rule_id, catalogue_slp1, upstream_slp1):
    a, b = _normalized(catalogue_slp1), _normalized(upstream_slp1)
    if a == b:
        return "exact"
    row = _collated_pairs().get(rule_id)
    if row and (a,b) == (row["catalogue_slp1"],row["upstream_slp1"]):
        return "reviewed_orthographic_variant"
    return None


@lru_cache(maxsize=1)
def _witness_data():
    import csv
    from .catalogue import load
    resources = files("sanskrit_engine").joinpath("data")
    doc = json.loads(resources.joinpath(DATA_FILE).read_text(encoding="utf-8"))
    if doc["backend_version"] != BACKEND_VERSION:
        raise ValueError("reference witness version mismatch")
    cases = doc["cases"]
    rows = list(csv.DictReader(resources.joinpath(CATALOGUE_FILE).read_text(
        encoding="utf-8").splitlines(), delimiter="\t"))
    rules = {row["rule_id"]: row for row in rows}
    if len(rules) != len(rows) or not rules.keys() <= {s.id for s in load()}:
        raise ValueError("duplicate or unknown reference rule identifier")
    if any(row["case_id"] not in cases for row in rows):
        raise ValueError("dangling reference witness")
    return cases, rules


def witness_data():
    """Return defensive copies; callers cannot change the cached ledger."""
    return deepcopy(_witness_data())


def validate_witnesses(engine=None, *, backend="all"):
    """Re-run all witness cases and verify rule step, branch hash and source text.

    Validation is behavioral regression evidence from this backend, not
    independent philological proof. May raise on a single missing witness.
    """
    from .catalogue import load
    if backend not in {"all", "python", "rust", "rust_current"}:
        raise ValueError("unknown verification backend")
    from .rust_reference import reference_backend_name
    if engine is None:
        with ReferenceEngine() as local:
            return validate_witnesses(local, backend=backend)
    from vidyut.lipi import Scheme, transliterate
    cases, rules = witness_data()
    cases = {key: req for key, req in cases.items() if backend == "all" or
             reference_backend_name(req) == backend}
    rules = {rid: row for rid, row in rules.items() if row["case_id"] in cases}
    results = {key: {d.fingerprint: d for d in engine.derive(req)} for key, req in cases.items()}
    text = {s.id: s.text for s in load()}
    counts = {"rules": len(rules), "cases": len(cases), "changed_terms": 0,
              "unchanged_or_initial_terms": 0}
    for rid, row in rules.items():
        if not source_alignment(rid, transliterate(text[rid], Scheme.Devanagari, Scheme.Slp1), row["source_slp1"]):
            raise ValueError(f"source text mismatch for {rid}")
        d = results[row["case_id"]].get(row["branch_sha256"])
        if d is None or d.text != row["output_slp1"]:
            raise ValueError(f"missing derivation for {rid}")
        index = int(row["step_index"])
        if not 0 <= index < len(d.steps):
            raise ValueError(f"invalid step for {rid}")
        step = d.steps[index]
        if step.source != "Ashtadhyayi" or step.rule != rid:
            raise ValueError(f"wrong rule step for {rid}")
        changed = index > 0 and step.terms != d.steps[index-1].terms
        label = "changed_terms" if changed else "unchanged_or_initial_terms"
        if row["event_kind"] != label:
            raise ValueError(f"wrong event classification for {rid}")
        counts[label] += 1
    return counts


def main():
    p = argparse.ArgumentParser(description=__doc__)
    sub = p.add_subparsers(dest="command", required=True)
    d = sub.add_parser("derive")
    d.add_argument("request", help="JSON request, SLP1 strings")
    r = sub.add_parser("rule")
    r.add_argument("rule_id")
    r.add_argument("--request", help="override default witness with a JSON request")
    v = sub.add_parser("verify")
    v.add_argument("--backend", choices=("all", "python", "rust", "rust_current"), default="all")
    args = p.parse_args()
    with ReferenceEngine() as engine:
        if args.command == "verify":
            print(json.dumps(validate_witnesses(engine, backend=args.backend), indent=2))
            return
        if args.command == "rule":
            results = engine.derive_for_rule(args.rule_id, json.loads(args.request) if args.request else None)
        else:
            results = engine.derive(json.loads(args.request))
        from dataclasses import asdict
        print(json.dumps([asdict(d) for d in results], ensure_ascii=False, indent=2))
        if not results:
            raise SystemExit(1)


if __name__ == "__main__":
    main()
