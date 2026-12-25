"""Prepare an isolated, pinned upstream checkout for survey and replay.

Usage: python tools/prepare_vidyut_rust.py SOURCE_TARBALL DEST_DIR
The archive is extracted into a new directory. No grammar operations
are modified: only input/output capture is inserted after derivations.
"""
import argparse
import hashlib
from pathlib import Path
import re
import tarfile

SHA = "730bf3814ce0ffb1f223ff3952950dd3fcd03a9c84b0542b3fb47295fcd000f8"
METHODS = {
    "derive_dhatus": ("dhatu", "args"),
    "derive_tinantas": ("tinanta", "args"),
    "derive_subantas": ("subanta", "subanta"),
    "derive_krdantas": ("krdanta", "krdanta"),
    "derive_taddhitantas": ("taddhitanta", "spec"),
    "derive_pratipadikas_inner": ("pratipadika", "spec"),
    "derive_stryantas": ("stryanta", "pratipadika"),
    "derive_samasas": ("samasa", "args"),
    "derive_vakyas": ("vakya", "padas"),
}


def prepare(archive, dest):
    if hashlib.sha256(archive.read_bytes()).hexdigest() != SHA:
        raise ValueError("upstream archive checksum mismatch")
    dest.mkdir(parents=True, exist_ok=True)
    root = dest / "vidyut-py-0.4.0"
    if root.exists():
        raise FileExistsError(root)
    with tarfile.open(archive) as tar:
        tar.extractall(dest, filter="data")
    pkg = root / "vidyut-prakriya"
    src = pkg / "src"
    here = Path(__file__).resolve().parent / "vidyut_rust"
    (src / "khagola_trace_format.rs").write_bytes((here / "trace_format.rs").read_bytes())
    lib = src / "lib.rs"
    lib.write_text(lib.read_text() + "\nmod khagola_trace_format;\n")
    c = pkg / "Cargo.toml"
    s = c.read_text()
    c.write_text(s.replace("[dependencies]\n", '[dependencies]\nserde_json = "=1.0.134"\n', 1))
    lock = root / "Cargo.lock"
    lock_text = lock.read_text()
    start = lock_text.index('name = "vidyut-prakriya"')
    end = lock_text.index("\n[[package]]", start)
    block = lock_text[start:end]
    if block.count(' "serde-wasm-bindgen",') != 1 or ' "serde_json",' in block:
        raise ValueError("unexpected upstream lockfile")
    block = block.replace(' "serde-wasm-bindgen",', ' "serde-wasm-bindgen",\n "serde_json",')
    lock.write_text(lock_text[:start] + block + lock_text[end:])
    p = src / "vyakarana.rs"
    s = p.read_text()
    # Locate only the known tagged function endings. No condition or
    # derivation step is changed, and the original return value is preserved.
    for name, (kind, arg) in METHODS.items():
        m = re.search(r"\bfn " + name + r"\([^\n]*\) -> Vec<Prakriya> \{", s)
        if not m:
            raise ValueError(f"missing function {name}")
        end = s.index("\n    }", m.end())
        body = s[m.end():end]
        if name == "derive_tinantas":
            if not body.endswith("\n        prakriyas"):
                raise ValueError(name)
            body = body[:-len("\n        prakriyas")]
        else:
            if not body.endswith("\n        stack.prakriyas()"):
                raise ValueError(name)
            body = body[:-len("\n        stack.prakriyas()")] + "\n        let prakriyas = stack.prakriyas();"
        body += (
            f'\n        if self.rule_choices.is_empty() && self.log_steps {{\n'
            f'            crate::khagola_trace_format::capture("{kind}", {arg}, &prakriyas, '
            'self.is_chandasi, self.use_svaras, self.nlp_mode);\n'
            '        }\n        prakriyas'
        )
        s = s[:m.end()] + body + s[end:]
    p.write_text(s)
    (pkg / "examples").mkdir(exist_ok=True)
    (pkg / "examples/khagola_replay.rs").write_bytes((here / "khagola_replay.rs").read_bytes())
    print(root)


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("archive", type=Path)
    parser.add_argument("destination", type=Path)
    args = parser.parse_args()
    prepare(args.archive, args.destination)
