"""Pinned classical sūtra catalogue. Presence does not imply executability."""
import argparse
import csv
import hashlib
import json
from importlib.resources import files
from dataclasses import dataclass
from .tripadi import rule_key

REVISION = "5c9491ee9f30ebc263ef405e30194688aa532085"
SOURCE = "https://github.com/sanskrit/ashtadhyayi/blob/" + REVISION + "/data/sutrANi.tsv"
SHA256 = "4e1cbc419a7e83278bcf8ecc5babbb0a85e6ed842ace09920b8cda4f0c8cc74e"
VERSION = "ashtadhyayi-sanskrit-tsv-" + REVISION[:12]
COUNT = 3983

@dataclass(frozen=True)
class Sutra:
    id: str
    text: str

def load():
    raw = files("sanskrit_engine").joinpath("data/sutranI.tsv").read_bytes()
    if hashlib.sha256(raw).hexdigest() != SHA256:
        raise ValueError("catalogue checksum mismatch")
    rows = csv.DictReader(raw.decode("utf-8").splitlines(),delimiter="\t")
    result, seen = [], set()
    for row in rows:
        rid, text = row["index"],row["sutra"]
        rule_key(rid)
        if rid in seen or not text.strip():
            raise ValueError("duplicate or empty sūtra")
        seen.add(rid)
        result.append(Sutra(rid,text))
    if len(result) != COUNT:
        raise ValueError("catalogue count mismatch")
    return tuple(result)

def lookup(rule_id):
    rule_key(rule_id)
    for sutra in load():
        if sutra.id == rule_id:
            return sutra
    raise KeyError(rule_id)

def install(db):
    """Import atomically into a separate, immutable source version."""
    from .corpus import _frozen
    entries = load()
    description = "Digital transcription: " + SOURCE + " sha256=" + SHA256
    values = [(VERSION,s.id,s.text,"sanskrit/ashtadhyayi sutrANi.tsv",
               SOURCE + "#L" + str(i+2),"","unreviewed")
              for i,s in enumerate(entries)]
    with db:
        existing = db.execute("SELECT description FROM grammar_version WHERE version=?",(VERSION,)).fetchone()
        if existing and existing[0] != description:
            raise ValueError("catalogue version metadata mismatch")
        current = db.execute("SELECT * FROM panini_rules WHERE version=?",(VERSION,)).fetchall()
        if current:
            if set(current) != set(values):
                raise ValueError("catalogue version content mismatch")
            return len(current)
        if _frozen(db,VERSION):
            raise ValueError("used catalogue version is frozen")
        db.execute("INSERT OR IGNORE INTO grammar_version VALUES(?,?)",(VERSION,description))
        db.executemany("INSERT INTO panini_rules VALUES(?,?,?,?,?,?,?)",values)
    return len(values)

def coverage():
    """Separate native bounded handlers and replay-witnessed reference coverage."""
    from .coverage_map import HANDLERS
    from .reference_backend import witness_data
    cases, reference = witness_data()
    from .rust_reference import reference_backend_name
    rust_ids = {rid for rid,row in reference.items() if reference_backend_name(cases[row["case_id"]]) == "rust"}
    current_ids = {rid for rid,row in reference.items() if reference_backend_name(cases[row["case_id"]]) == "rust_current"}
    from .pvm_reference import witness_data as pvm_witnesses
    pvm = pvm_witnesses()
    references = set(reference) | set(pvm)
    if set(reference) & set(pvm):
        raise ValueError("duplicate reference mapping across backends")
    ids = {s.id for s in load()}
    unknown = (set(HANDLERS) | references) - ids
    if unknown:
        raise ValueError("handler references missing from catalogue: " + repr(unknown))
    combined = set(HANDLERS) | references
    overlap = set(HANDLERS) & references
    chapters = {}
    for chapter in range(1,9):
        total = sum(rule_key(i)[0] == chapter for i in ids)
        bounded = sum(rule_key(i)[0] == chapter for i in HANDLERS)
        ref = sum(rule_key(i)[0] == chapter for i in references)
        union = sum(rule_key(i)[0] == chapter for i in combined)
        chapters[str(chapter)] = {"catalogue":total,"bounded_handlers":bounded,
                                  "reference_witnessed":ref,"combined_mapped":union,
                                  "without_either_mapping":total-union}
    return {"catalogue":len(ids),"bounded_handler_rules":len(HANDLERS),
            "without_mapped_handler":len(ids)-len(HANDLERS),
            "reference_witnessed_rules": len(references),
            "reference_pvm_rules":len(pvm),
            "reference_python_rules":len(reference)-len(rust_ids)-len(current_ids),
            "reference_rust_rules":len(rust_ids),
            "reference_current_rules":len(current_ids),
            "reference_new_rules":len(references-set(HANDLERS)),
            "reference_term_change_rules":sum(r["event_kind"]=="changed_terms" for r in reference.values()),
            "reference_overlap_native":len(overlap),
            "combined_mapped_rules":len(combined),
            "without_either_mapping":len(ids)-len(combined),
            "chapters":chapters,
            "handlers":dict(sorted(HANDLERS.items(),key=lambda kv:rule_key(kv[0])))}

def main():
    p = argparse.ArgumentParser(description=__doc__)
    sub = p.add_subparsers(dest="command",required=True)
    q=sub.add_parser("get"); q.add_argument("rule")
    q=sub.add_parser("list"); q.add_argument("--chapter",type=int,choices=range(1,9))
    c=sub.add_parser("coverage")
    c.add_argument("--all",action="store_true",help="emit per-sūtra TSV ledger")
    q=sub.add_parser("install"); q.add_argument("database")
    args=p.parse_args()
    if args.command == "get":
        s=lookup(args.rule); print(s.id,s.text)
    elif args.command == "list":
        for s in load():
            if args.chapter is None or rule_key(s.id)[0] == args.chapter:
                print(s.id,s.text,sep="\t")
    elif args.command == "coverage":
        if args.all:
            from .coverage_map import HANDLERS
            from .reference_backend import witness_data, _collated_pairs
            cases, reference = witness_data()
            from .rust_reference import reference_backend_name
            from .pvm_reference import witness_data as pvm_witnesses
            pvm = pvm_witnesses()
            print("rule_id\tstatus\thandler\treference_status\treference_witness\treference_event\tcombined_status\treference_backend\treference_source_alignment")
            for s in load():
                ref = reference.get(s.id, {})
                native = s.id in HANDLERS
                pvm_ref = pvm.get(s.id)
                if pvm_ref:
                    print(s.id, "bounded" if native else "unmapped",
                          HANDLERS.get(s.id,""), "witnessed", pvm_ref.test,
                          pvm_ref.event_kind, "both" if native else "reference",
                          "panini_vm", "exact", sep="\t")
                    continue
                combined = "both" if native and ref else "native" if native else "reference" if ref else "unmapped"
                backend = reference_backend_name(cases[ref["case_id"]]) if ref else ""
                alignment = ("reviewed_orthographic_variant" if s.id in _collated_pairs() else "exact") if ref else ""
                print(s.id, "bounded" if native else "unmapped",
                      HANDLERS.get(s.id,""), "witnessed" if ref else "unmapped",
                      ref.get("case_id",""), ref.get("event_kind",""), combined, backend, alignment, sep="\t")
        else:
            print(json.dumps(coverage(),ensure_ascii=False,indent=2))
    else:
        from .corpus import connect
        db=connect(args.database)
        try: print("Imported",install(db),"sūtras")
        finally: db.close()

if __name__ == "__main__":
    main()
