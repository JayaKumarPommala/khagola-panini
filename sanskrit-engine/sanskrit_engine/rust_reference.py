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
CURRENT_RUST_ENV = "KHAGOLA_VIDYUT_CURRENT_REPLAY"
CURRENT_RUST_SIGNATURE = "khagola-vidyut-replay b93b06f6e82f3205fa0ab7a3fc648171616a7fe6 protocol-2"
RUST_KINDS = frozenset("rust_" + x for x in (
    "dhatu", "tinanta", "subanta", "krdanta", "taddhitanta",
    "pratipadika", "stryanta", "samasa", "vakya",
))

CURRENT_RUST_KINDS = frozenset(x.replace("rust_", "rust_current_", 1) for x in RUST_KINDS)

def is_current_rust_request(request):
    return (isinstance(request, dict) and isinstance(request.get("kind"), str)
            and request["kind"] in CURRENT_RUST_KINDS)

def reference_backend_name(request):
    return "rust_current" if is_current_rust_request(request) else "rust" if is_rust_request(request) else "python"

def is_rust_request(request):
    return (isinstance(request, dict) and isinstance(request.get("kind"), str)
            and request["kind"] in RUST_KINDS | CURRENT_RUST_KINDS)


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
    def __init__(self, executable=None, *, current=False):
        self._current = current
        env = CURRENT_RUST_ENV if current else RUST_ENV
        signature = CURRENT_RUST_SIGNATURE if current else RUST_SIGNATURE
        path = executable or os.environ.get(env)
        if not path:
            raise RuntimeError(f"Rust reference executable not configured; set {env}")
        path = str(Path(path).resolve())
        try:
            probe = subprocess.run([path, "--version"], check=True, capture_output=True,
                                   encoding="utf-8", timeout=10)
        except (OSError, subprocess.SubprocessError) as exc:
            raise RuntimeError("cannot launch Rust reference executable") from exc
        if probe.stdout.strip() != signature:
            raise RuntimeError("incompatible Rust reference protocol or version")
        self._process = subprocess.Popen([path], stdin=subprocess.PIPE, stdout=subprocess.PIPE,
                                         encoding="utf-8", bufsize=1)

    def derive(self, request):
        check_request(request)
        if is_current_rust_request(request) != self._current:
            raise ValueError("request does not match the selected Rust revision")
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
