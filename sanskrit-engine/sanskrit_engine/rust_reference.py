"""Opt-in JSONL bridge to the pinned Vidyut Rust replay executable.

The Rust API exposes grammatical argument types that the Python wheel
does not expose. A caller must explicitly configure the executable path.
"""
import json
import os
from pathlib import Path
import subprocess

RUST_ENV = "KHAGOLA_VIDYUT_RUST_REPLAY"
RUST_SIGNATURE = "khagola-vidyut-replay py-0.4.0 protocol-1"
RUST_KINDS = frozenset("rust_" + x for x in (
    "dhatu", "tinanta", "subanta", "krdanta", "taddhitanta",
    "pratipadika", "stryanta", "samasa", "vakya",
))


def is_rust_request(request):
    return (isinstance(request, dict) and isinstance(request.get("kind"), str)
            and request["kind"] in RUST_KINDS)


def check_request(request):
    if not is_rust_request(request) or set(request) != {"kind", "args", "options"}:
        raise ValueError("invalid Rust reference request fields")
    opts = request["options"]
    if not isinstance(opts, dict) or set(opts) != {"chandasi", "svaras", "nlp"} or any(
            not isinstance(x, bool) for x in opts.values()):
        raise ValueError("invalid Rust reference options")
    if not isinstance(request["args"], (dict, list)):
        raise ValueError("Rust reference args must be serialized typed arguments")


class RustReplay:
    def __init__(self, executable=None):
        path = executable or os.environ.get(RUST_ENV)
        if not path:
            raise RuntimeError(f"Rust reference executable not configured; set {RUST_ENV}")
        path = str(Path(path).resolve())
        try:
            probe = subprocess.run([path, "--version"], check=True, capture_output=True,
                                   encoding="utf-8", timeout=10)
        except (OSError, subprocess.SubprocessError) as exc:
            raise RuntimeError("cannot launch Rust reference executable") from exc
        if probe.stdout.strip() != RUST_SIGNATURE:
            raise RuntimeError("incompatible Rust reference protocol or version")
        self._process = subprocess.Popen([path], stdin=subprocess.PIPE, stdout=subprocess.PIPE,
                                         encoding="utf-8", bufsize=1)

    def derive(self, request):
        check_request(request)
        p = self._process
        if p is None or p.poll() is not None:
            raise RuntimeError("Rust reference executable has stopped")
        # One request in flight. The caller owns this bridge; not thread-safe.
        try:
            p.stdin.write(json.dumps(request, ensure_ascii=True, separators=(",", ":")) + "\n")
            p.stdin.flush()
            line = p.stdout.readline()
            if not line:
                raise RuntimeError("Rust reference executable closed its output")
            response = json.loads(line)
        except (OSError, ValueError) as exc:
            raise RuntimeError("invalid Rust reference response") from exc
        if "error" in response:
            raise ValueError(f"Rust reference rejected request: {response['error']}")
        from .reference_backend import Derivation, Step
        return tuple(Derivation(text, tuple(Step(source, code, tuple(terms))
                                             for source, code, terms in steps))
                     for text, steps in response["branches"])

    def close(self):
        p = self._process
        if p is None:
            return
        self._process = None
        if p.stdin:
            p.stdin.close()
        try:
            p.wait(timeout=5)
        except subprocess.TimeoutExpired:
            p.kill()
            p.wait()
        if p.stdout:
            p.stdout.close()

    def __enter__(self):
        return self

    def __exit__(self, *_):
        self.close()
