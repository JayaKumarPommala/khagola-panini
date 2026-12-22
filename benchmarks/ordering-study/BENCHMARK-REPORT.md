# Khagola benchmark results

## Scope

Rerun on x86-64, GCC 14.2.0 and Node v24.24.0. Source snapshot of
JayaKumarPommala/khagola, engine/astro-kalachakra; source-manifest.json pins
the local Git blob contents. No upstream changes were made. Timings are local
wall-clock medians and can vary with host load. Hardware counters and Yosys
were unavailable.

## Results

| Experiment | Result |
|---|---|
| Exact ordering, equal-weight sampled classes | Graha 18 to 12 runs, house 26 to 9, sign 96 to 64 |
| C membership | 3,366 cases pass |
| Wasm membership | 3,468 cases pass |
| Fixed-mask both_affected | 262,144 pairs pass per backend |
| C11 vs Wasm numeric kernel | 10,000 requests, 9,900 successful, 100 invalid; all successful 128-word outputs and statuses agree |
| Direct vs table, C | 2.116 vs 2.516 ns/query |
| Direct vs table, Wasm | 1.307 vs 1.500 ns/query |
| Packed vs scalar, 64 lanes | 52.528 vs 5.143 ns/request |
| Packed evaluate only, 64 lanes | 0.359 ns/request |
| Source-order cache, repeated | 832.68 original vs 884.16 cached ns/request |
| Source-order cache, adjacent Moon | 942.80 original vs 1030.63 cached ns/request |
| Source-order cache, random Moon | 1196.24 original vs 1427.03 cached ns/request |

These numbers come from one run. The packed test uses five representative
source-derived predicates and scalar packing, not the complete kernel.
The fixed-mask test does not model dynamic negative masks. The cache is a
value-keyed experiment in the real numeric kernel, not a transitive scheduler.
The C and Wasm comparison covers the integer numeric kernel, not the
floating-point application layer. Invalid output words are not compared.
The input corpus includes boundary and invalid examples but is not exhaustive.

## Dirty-mask prototype

Five representative predicates, seven fields, 4,096 sequential states per
scenario. Explicit validity masks are included. Full recomputation and
incremental outputs matched in all 12,288 cases. This is a standalone
prototype and has not been integrated into the Khagola compiler.

See dirty-results.txt for measured times and affected-node counts.
The precomputed dirty variant excludes change detection. The inclusive variant
compares adjacent states to construct the dirty mask.

## Hardware

rtl/ contains generated Verilog and Yosys scripts comparing canonical
decoding, canonical-to-rank conversion, and already-rank-encoded inputs.
The Python generator checks mathematical encoding equivalence, including
invalid codes. No RTL simulator or synthesis tool was available, so generated
Verilog was not simulated or synthesized. There are no measured LUT,
frequency, area, power or toggle results. Rank-input mode changes the input
encoding and excludes the cost of conversion.

## Limitations and decisions

The optimizer minimizes weighted contiguous runs, not machine cycles.
The sampled classes have unit weights, and sign classes include rotations of
relative-house masks. Rank conversion can cost a table lookup. Canonical IDs
remain necessary for existing arithmetic and output. Performance results do
not justify shipping the experimental cache or scalar-transpose path.

Hardware performance counters returned ENOENT for instructions, branch misses
and L1 data-cache misses. Cycles per lane were not measured. The test does not
establish cross-platform floating-point agreement or whole-application speedup.

## Reproduction

Run bash run.sh on Linux with GCC, Node, Python 3 and Git. Yosys is optional.
The script builds under /tmp and generates local outputs. It requires the
included source snapshot and does not modify the upstream repository.
