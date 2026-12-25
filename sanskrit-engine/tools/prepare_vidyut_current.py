"""Prepare the exact 2026-12-24 Vidyut revision for trace capture/replay.

This is separate from prepare_vidyut_rust.py; the tagged replay format and
the previous witness archive remain supported unchanged.
"""
import argparse
import hashlib
from pathlib import Path
import re
import tarfile

REVISION = "b93b06f6e82f3205fa0ab7a3fc648171616a7fe6"
SHA = "111f6883da1e421b5e190e7f458bea7271a6c0fd29898565eb8b4df438641cde"
SIGNATURE = f"khagola-vidyut-replay {REVISION} protocol-2"


def prepare(archive, dest):
    if hashlib.sha256(archive.read_bytes()).hexdigest() != SHA:
        raise ValueError("upstream archive checksum mismatch")
    dest.mkdir(parents=True, exist_ok=True)
    root = dest / ("vidyut-" + REVISION)
    if root.exists():
        raise FileExistsError(root)
    with tarfile.open(archive) as tar:
        tar.extractall(dest, filter="data")
    pkg = root / "vidyut-prakriya"
    src = pkg / "src"
    here = Path(__file__).resolve().parent / "vidyut_rust"
    trace = (here / "trace_format.rs").read_text()
    trace = trace.replace('Rule::Kaumudi(_) => "Kaumudi",', 'Rule::Kaumudi(_) => "Kaumudi",\n                Rule::Anyatra(_) => "Anyatra",')
    trace = trace.replace('format!("rust_{}", kind)', 'format!("rust_current_{}", kind)')
    (src / "khagola_trace_format.rs").write_text(trace)
    lib = src / "lib.rs"
    lib.write_text(lib.read_text() + "\nmod khagola_trace_format;\n")
    c = pkg / "Cargo.toml"
    c.write_text(c.read_text().replace("[dependencies]\n", '[dependencies]\nserde_json = "=1.0.134"\n', 1))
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
    methods = {
        "derive_dhatus": ("dhatu", "args"),
        "derive_tinantas": ("tinanta", "args"),
        "derive_subantas": ("subanta", "subanta"),
        "derive_krdantas": ("krdanta", "krdanta"),
        "derive_taddhitantas": ("taddhitanta", "spec"),
        "derive_pratipadikas_inner": ("pratipadika", "spec"),
        "derive_stryantas": ("stryanta", "&stryanta"),
        "derive_samasas": ("samasa", "args"),
        "derive_vakyas": ("vakya", "padas"),
    }
    for name, (kind, arg) in methods.items():
        m = re.search(r"\bfn " + name + r"\([^\n]*\) -> Vec<Prakriya> \{", s)
        if not m:
            raise ValueError(f"missing function {name}")
        end = s.index("\n    }", m.end())
        body = s[m.end():end]
        ret = {"derive_tinantas":"prakriyas", "derive_vakyas":"ret"}.get(name)
        if ret:
            last = "\n        " + ret
            if not body.endswith(last):
                raise ValueError(name)
            body = body[:-len(last)]
        else:
            ret = "prakriyas"
            last = "\n        stack.prakriyas()"
            if not body.endswith(last):
                raise ValueError(name)
            body = body[:-len(last)] + "\n        let prakriyas = stack.prakriyas();"
        body += (
            f'\n        if self.rule_choices.is_empty() && self.log_steps {{\n'
            f'            crate::khagola_trace_format::capture("{kind}", {arg}, &{ret}, '
            'self.is_chandasi, self.use_svaras, self.nlp_mode);\n'
            f'        }}\n        {ret}'
        )
        s = s[:m.end()] + body + s[end:]
    p.write_text(s)
    replay = (here / "khagola_replay.rs").read_text()
    replay = replay.replace('Rule::Kaumudi(_) => "Kaumudi",', 'Rule::Kaumudi(_) => "Kaumudi",\n                Rule::Anyatra(_) => "Anyatra",')
    replay = replay.replace('"rust_', '"rust_current_')
    replay = replay.replace('call!(Pratipadika, derive_stryantas)', 'call!(Stryanta, derive_stryantas)')
    replay = replay.replace('khagola-vidyut-replay py-0.4.0 protocol-1', SIGNATURE)
    (pkg / "examples/khagola_replay.rs").write_text(replay)
    print(root)


if __name__ == "__main__":
    p = argparse.ArgumentParser(description=__doc__)
    p.add_argument("archive", type=Path)
    p.add_argument("destination", type=Path)
    a = p.parse_args()
    prepare(a.archive, a.destination)
