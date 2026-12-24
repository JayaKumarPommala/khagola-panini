"""Compare the reference and declarative vowel junction paths.

Run from project root:
    python3 benchmarks/bench_grammar_vm.py --iterations 50000 --repeats 7
Results are local-process measurements, not portable performance claims.
"""
import argparse
import sys
from pathlib import Path
from statistics import median
from time import perf_counter_ns

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))

from sanskrit_engine import join
from sanskrit_engine.declarative import vowel_junction
from sanskrit_engine.stop_sandhi import join_stops


def measure(function, iterations, repeats):
    function()
    samples = []
    for _ in range(repeats):
        start = perf_counter_ns()
        for _ in range(iterations):
            function()
        samples.append((perf_counter_ns() - start) / iterations)
    return median(samples)


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--iterations", type=int, default=50000)
    parser.add_argument("--repeats", type=int, default=7)
    args = parser.parse_args()
    if args.iterations < 1 or args.repeats < 1:
        parser.error("iterations and repeats must be positive")
    cases = (
        ("vowel reference join(a, i)", lambda: join("a", "i")),
        ("vowel compiled junction(a, i)", lambda: vowel_junction("a", "i")),
        ("compiled stop chain(tat + ca)",
         lambda: join_stops("tat", "ca", pada_boundary=True, samhita=True)),
    )
    for name, function in cases:
        ns = measure(function, args.iterations, args.repeats)
        print(f"{name}: {ns:.0f} ns/call ({1e9/ns:.0f} calls/s, median)")


if __name__ == "__main__":
    main()
