"""Reproducible traced derivation and witness-replay benchmarks.

These measure requests (not individual sūtras). Common workloads compare
the same surface form across engines, using native IAST and reference SLP1.
"""
import argparse
from pathlib import Path
import platform
import statistics
import sys
from time import perf_counter_ns

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))
from sanskrit_engine import conjugate, inflect
from sanskrit_engine.reference_backend import ReferenceEngine, validate_witnesses, witness_data


def measure(fn, iterations, repeats):
    for _ in range(min(100, iterations)):
        fn()
    samples = []
    for _ in range(repeats):
        t0 = perf_counter_ns()
        for _ in range(iterations):
            fn()
        samples.append((perf_counter_ns()-t0)/iterations)
    return round(statistics.median(samples)), round(min(samples)), round(max(samples))


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--iterations", type=int, default=10000)
    parser.add_argument("--repeats", type=int, default=5)
    parser.add_argument("--backend", choices=("all", "python", "rust"), default="all")
    args = parser.parse_args()
    if args.iterations < 1 or args.repeats < 1:
        parser.error("iterations and repeats must be positive")
    e = ReferenceEngine()
    bhu = dict(kind="tinanta", root="BU", gana="Bhvadi", lakara="Lat", prayoga="Kartari",
               purusha="Prathama", vacana="Eka")
    rama = dict(kind="subanta", stem="rAma", linga="Pum", vibhakti="Prathama", vacana="Eka")
    assert conjugate("bhū", "prathama", "singular").output == "bhavati"
    assert {p.text for p in e.derive(bhu)} == {"Bavati"}
    assert inflect("rāma", "nominative", "singular").output == "rāmaḥ"
    assert {p.text for p in e.derive(rama)} == {"rAmaH"}
    cases, rules = witness_data()
    from sanskrit_engine.rust_reference import is_rust_request
    cases = {key:req for key,req in cases.items() if args.backend == "all" or
             (is_rust_request(req) == (args.backend == "rust"))}
    rules = {k:r for k,r in rules.items() if r["case_id"] in cases}
    workloads = {
        "native_bhu": lambda: conjugate("bhū", "prathama", "singular"),
        "reference_bhu": lambda: e.derive(bhu),
        "native_rama": lambda: inflect("rāma", "nominative", "singular"),
        "reference_rama": lambda: e.derive(rama),
    }
    print(platform.python_version(), platform.platform(), f"n={args.iterations}, repeats={args.repeats}")
    print("workload median_ns/request min max")
    for name, fn in workloads.items():
        print(name, *measure(fn, args.iterations, args.repeats))
    # Recompute every mapped trace and compare source, branch hash and event.
    print("witness_suite median_ns/suite min max")
    try:
        print("validate", *measure(lambda: validate_witnesses(e, backend=args.backend), 1, args.repeats))
        print(f"backend={args.backend} cases={len(cases)} rules={len(rules)}")
    finally:
        e.close()


if __name__ == "__main__":
    main()
