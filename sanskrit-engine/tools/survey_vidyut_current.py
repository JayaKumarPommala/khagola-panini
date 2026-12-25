"""Probe real typed Vidyut requests using lexical items from pinned upstream sources.

Writes only novel observed trace events. Probe inputs are not independent
grammatical correctness assertions; the witness extension independently replays
each selected derivation and checks its source text.
"""
import argparse
import csv
import json
from pathlib import Path
import re
import subprocess
from collections import Counter

from sanskrit_engine.catalogue import load
from sanskrit_engine.coverage_map import HANDLERS
from sanskrit_engine.reference_backend import witness_data

WORD = re.compile(r'"([aAiIuUfFxXeEoOMHkKgGNcCjJYwWqQRtTdDnpPbBmyrlvSzshL]+)"')
OPT = {"chandasi": False, "nlp": False, "svaras": False}


def basic(text):
    return {"Basic": {"is_avyaya": False, "is_nyap": False, "text": text}}


def request(kind, args, **opts):
    return {"kind": "rust_current_" + kind, "args": args, "options": OPT | opts}


def enum_names(src, name):
    block = src.split("pub enum " + name + " {", 1)[1].split("\n}", 1)[0]
    return re.findall(r"^    ([a-zA-Z][a-zA-Z0-9_]*),$", block, re.M)


def requests(src):
    tadd = (src / "args/taddhita.rs").read_text()
    affixes = enum_names(tadd, "Taddhita")
    meanings = enum_names(tadd, "TaddhitaArtha")
    gp = (src / "ganapatha.rs").read_text()
    files = sorted((src / "taddhita").glob("*.rs"))
    words = set(WORD.findall(gp))
    for p in files:
        words.update(WORD.findall(p.read_text()))
    # Prioritize stems explicitly appearing in taddhita implementations.
    local = sorted(set(w for p in files for w in WORD.findall(p.read_text())))
    for stem in local + sorted(words - set(local)):
        for affix in affixes:
            yield request("taddhitanta", dict(pratipadika=basic(stem), taddhita=affix,
                                             artha=None, require=None))
    # Focus explicit semantic contexts on the source block lexical items
    # and affixes. Also include stems from the cited gana lists.
    for p in files:
        s = p.read_text()
        positions = [(m.start(), m.group(1)) for m in re.finditer(r"with_context\(\s*(?:TaddhitaArtha::)?([A-Za-z][A-Za-z0-9_]*),", s)]
        for i, (start, meaning) in enumerate(positions):
            if meaning not in meanings:
                continue
            stop = positions[i+1][0] if i+1 < len(positions) else len(s)
            block = s[start:stop]
            stems = set(WORD.findall(block)) | {"go", "deva", "rAma", "agni", "rAjan", "putra", "Sata", "mAsa", "Dhana", "kASi", "grAma"}
            for g in re.findall(r"gana::([A-Z_0-9]+)", block):
                m = re.search(r"\b" + g + r"\s*:[^=]*=\s*&?\[([^\]]+)\]", gp, re.S)
                if m:
                    stems.update(WORD.findall(m[1]))
            af = sorted(set(re.findall(r"(?:P::|Taddhita::)([A-Za-z][A-Za-z0-9_]*)", block)) & set(affixes))
            # Unqualified imported affixes occur throughout these modules.
            af = sorted(set(af) | (set(re.findall(r"\b[A-Za-z][A-Za-z0-9_]*\b", block)) & set(affixes)))
            for stem in sorted(stems):
                for affix in af or affixes:
                    yield request("taddhitanta", dict(pratipadika=basic(stem), taddhita=affix,
                                                     artha=meaning, require=None))



def extra_requests(src):
    dhatupatha = src.parent / "data/dhatupatha.tsv"
    ganas = ("Bhvadi","Adadi","Juhotyadi","Divadi","Svadi","Tudadi",
             "Rudhadi","Tanadi","Kryadi","Curadi")
    def root(code, gana, prefixes=(), gatis=()):
        return {"Mula": dict(aupadeshika=code,gana=gana,antargana=None,
                            sanadi=[],prefixes=list(prefixes),gatis=list(gatis),artha=None)}
    def krt(dhatu, affix, **more):
        return dict(dhatu=dhatu,krt={"Base":affix},artha=None,lakara=None,
                    prayoga=None,upapada=None,require=None) | more
    # Gati is distinct from a plain upasarga. Probe typed GatiKind values.
    gati_words = ("sad","asad","puras","astam","acCa","upAje","anvAje",
                  "urasi","manasi","maDye","pade","nivacane","haste","pARO",
                  "prADvam","jIvikA","upanizad")
    for word in gati_words:
        for code,gana in (("qukf\\Y","Tanadi"),("gamx~","Bhvadi"),("BU","Bhvadi")):
            yield request("krdanta",krt(root(code,gana,[word],[[0,"Pada"]]),"ktvA"))
    # qAc and cvi have their own gati semantics, rather than free prefix concatenation.
    stem_words=set(WORD.findall((src/"taddhita/svarthika_prakarana.rs").read_text()))
    for word in sorted(stem_words):
        for kind in ("DAc","Cvi"):
            for code,gana in (("qukf\\Y","Tanadi"),("BU","Bhvadi"),("asa~","Adadi")):
                yield request("krdanta",krt(root(code,gana,[word],[[0,kind]]),"ktvA"))
    # Sweep actual Dhātupāṭha entries and BaseKrt forms with chandasi enabled.
    # This is a contextual probe, not a claim that all outputs are attested in usage.
    ks=enum_names((src/"args/krt.rs").read_text(),"BaseKrt")
    with dhatupatha.open() as f:
        for row in csv.DictReader(f,delimiter="\t"):
            code=row["code"]
            group=int(code.split(".")[0])
            if not 1<=group<=10 or row["dhatu"]=="-":
                continue
            d=root(row["dhatu"],ganas[group-1])
            for affix in ks:
                yield request("krdanta",krt(d,affix),chandasi=True)
    # Inflected lexical items and feminine morphology.
    for word in sorted(set(WORD.findall((src/"stritva.rs").read_text())) |
                       set(WORD.findall((src/"samjna.rs").read_text())) |
                       set(WORD.findall((src/"angasya/subanta.rs").read_text()))):
        yield request("stryanta",dict(pratipadika=basic(word),artha=None,require=None))
        for ling in ("Pum","Stri","Napumsaka"):
            for vibh in ("Prathama","Dvitiya","Trtiya","Caturthi","Panchami","Sasthi","Saptami"):
                for vac in ("Eka","Dvi","Bahu"):
                    yield request("subanta",dict(pratipadika=basic(word),is_avyaya=False,
                                                is_bhashita_pumska=False,linga=ling,vacana=vac,vibhakti=vibh))


def scan(src, binary, capture, previous, extra=False):
    _, rows = witness_data()
    missing = {x.id for x in load()} - set(rows) - set(HANDLERS)
    already = set()
    if previous:
        for line in previous.open():
            for _, steps in json.loads(line)["branches"]:
                already.update(rid for typ, rid, _ in steps if typ == "Ashtadhyayi")
    targets = missing - already
    discovered = set()
    counts = Counter()
    p = subprocess.Popen([str(binary)], stdin=subprocess.PIPE, stdout=subprocess.PIPE, text=True, bufsize=1)
    try:
        with capture.open("w",encoding="utf-8") as out:
            for i, req in enumerate(extra_requests(src) if extra else requests(src), 1):
                p.stdin.write(json.dumps(req, separators=(",", ":"))+"\n")
                p.stdin.flush()
                line = p.stdout.readline()
                if not line:
                    raise RuntimeError("replay stopped")
                response = json.loads(line)
                if "error" in response:
                    counts["rejected"] += 1
                    continue
                counts[req["kind"]] += 1
                branches = response["branches"]
                found = {rid for _, steps in branches for typ, rid, _ in steps
                         if typ == "Ashtadhyayi"} & targets
                new = found - discovered
                if new:
                    discovered.update(new)
                    out.write(json.dumps({"test": "probe:"+str(i), "request": req,
                                          "branches": branches}, separators=(",", ":"))+"\n")
                    out.flush()
                    print(i, len(discovered), " ".join(sorted(new)), flush=True)
                if i % 25000 == 0:
                    print("requests",i,"novel",len(discovered),flush=True)
    finally:
        p.stdin.close()
        p.wait()
        p.stdout.close()
    print("completed",dict(counts),"novel",len(discovered))


if __name__ == "__main__":
    p=argparse.ArgumentParser(description=__doc__)
    p.add_argument("source", type=Path)
    p.add_argument("binary", type=Path)
    p.add_argument("capture", type=Path)
    p.add_argument("--previous", type=Path)
    p.add_argument("--extra",action="store_true")
    a=p.parse_args()
    scan(a.source,a.binary,a.capture,a.previous,a.extra)
