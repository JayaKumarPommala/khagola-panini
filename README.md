# Khagola Panini

A reproducible study of Pāṇini-inspired symbol ordering and discrete rule execution in Khagola.

## Start here

- [Benchmark report](benchmarks/ordering-study/BENCHMARK-REPORT.md)
- [Benchmark scripts and source snapshot](benchmarks/ordering-study/)
- [Source provenance and blob hashes](benchmarks/ordering-study/source-manifest.json)
- [Generated RTL and Yosys scripts](benchmarks/ordering-study/rtl/)

## Reproduce

On Linux, install GCC, Node.js, Python 3 and Git, then run:

```sh
cd benchmarks/ordering-study
bash run.sh
```

Yosys is optional. Without it, the run checks the mathematical encodings and generates RTL, but does not synthesize hardware. Results are written alongside the scripts. Timings depend on the host.

## Layout

The study directory contains the optimizer, C and Wasm tests, incremental evaluation experiments, raw result files, and a pinned Khagola source snapshot under `source/`. The report describes the scope and limitations. The snapshot comes from [Khagola](https://github.com/JayaKumarPommala/khagola/tree/engine/astro-kalachakra).

## Findings

Direct masks outperformed table lookup in the local microbenchmark. Scalar evaluation beat the tested end-to-end packing path. Sparse updates benefited from a standalone dirty-mask prototype. Hardware area, timing and power remain unmeasured.
