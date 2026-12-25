# Expanded Pāṇini reference execution — 0.23.0

## Result

The second large mapping run adds **834** previously unmapped distinct
Aṣṭādhyāyī identifiers, all with exact source-text alignment and
live replay of a captured rule step. 707 have a changed intermediate
term list; 127 have an initial or unchanged term list. None of these
is classified as a native Khagola implementation.

| Metric | v0.22.0 | v0.23.0 |
|---|---:|---:|
| Native bounded handler IDs | 95 | 95 |
| Python-interface reference IDs | 877 | 877 |
| Rust-interface additional reference IDs | 0 | 834 |
| Total reference IDs | 877 | 1,711 |
| Native/reference overlap | 49 | 49 |
| Distinct union | 923 | 1,757 |
| Unmapped under either path | 3,060 | 2,226 |
| Unmapped native handlers | 3,888 | 3,888 |

Combined bounded mapping coverage: 44.11%. Full Aṣṭādhyāyī execution and
independent textual validation remain incomplete.

## Why the Rust interface

The optional Vidyut 0.4.0 Python interface is limited to basic
`Dhatu`, `Pada` and `Pratipadika` arguments. The tagged Rust crate
also supports compounds, sentence-level sandhi, explicit upapada and
kṛt/taddhita semantic conditions, nested derivations and feminine
formations. This extension invokes those actual upstream operations
rather than approximating them with surface text.

The tagged [upstream release](https://github.com/ambuda-org/vidyut/tree/py-0.4.0)
is downloaded only during preparation; the runtime uses a local executable.

- Source archive SHA-256:
  `730bf3814ce0ffb1f223ff3952950dd3fcd03a9c84b0542b3fb47295fcd000f8`
- Source sūtra table SHA-256:
  `f2ff798707e8b8ea20dd5cf20a7bbcc4b849f0ab4d726a0a4af890ef87b7e87c`
- Rust 1.85.1, Vidyut crate from tag `py-0.4.0` (crate version 0.2.0);
  Python optional wheel `vidyut==0.4.0`.
- MIT attribution: [THIRD_PARTY_VIDYUT.md](THIRD_PARTY_VIDYUT.md).

## Capture and verify

The preparation tool instruments only the return paths of the upstream
public derivation methods in an isolated temporary checkout. It preserves
the unmodified return values and does not change grammatical decisions or
assertions. A completed derivation records its typed, serializable arguments,
the three configuration flags, every returned branch and its trace.
Requests containing explicit nonempty upstream rule-choice overrides are
not captured because the replay protocol does not yet model them. No
upstream tests are copied into Khagola or rewritten to make them pass.

The pinned upstream integration suite completed with **3,096 passed,
zero failed, 181 ignored**. There were 15,073 nonempty, logged derivation
records in passing tests. For example the records include:

| Request kind | Captured | Retained new witness inputs |
|---|---:|---:|
| Finite verb | 7,546 | 110 |
| Primary derivation | 3,322 | 195 |
| Nominal | 2,139 | 65 |
| Secondary derivation | 1,582 | 275 |
| Compound | 277 | 58 |
| Vākya / inter-word sandhi | 198 | 8 |
| Dhātu | 9 | 2 |
| Total | 15,073 | 713 |

A source-ID filter excludes non-Aṣṭādhyāyī sources, unknown or suffixed
IDs, and any source text discrepancy (the same strict normalization as
v0.22.0). Of the observed IDs, 82 had a text discrepancy and 19 were
unknown or subrule identifiers; none was added using those observations.
The 834 newly observed eligible IDs all replayed. The tool selects a
compact set cover of inputs that reproduces the exact branch SHA-256,
surface, zero-based step and rule/source pair, preferring visible term
changes. This is trace-based execution evidence, not proof of every
interpretation or every conditional context. A record from a passing
test may not have been individually asserted by that test.

The previous 877 Python-interface witness rows and 461 stored input
requests remain semantically unchanged. The extension writes 713 new
input recipes and 834 new rule rows. Provenance names for the upstream
passing tests are in `reference_witnesses.json` under
`rust_surveys[].case_tests`. No precomputed trace is used as runtime output.

## Build and use

From `sanskrit-engine/` on Linux with Python 3.12 and Rust 1.85.1:

```sh
python -m pip install '.[reference]'
curl -fL https://codeload.github.com/ambuda-org/vidyut/tar.gz/refs/tags/py-0.4.0 -o /tmp/vidyut-tag.tar.gz
python tools/prepare_vidyut_rust.py /tmp/vidyut-tag.tar.gz /tmp/vidyut-replay
(
 cd /tmp/vidyut-replay/vidyut-py-0.4.0
 CARGO_PROFILE_RELEASE_DEBUG=0 cargo +1.85.1 build -p vidyut-prakriya --example khagola_replay --release --locked
)
export KHAGOLA_VIDYUT_RUST_REPLAY=/tmp/vidyut-replay/vidyut-py-0.4.0/target/release/examples/khagola_replay
python -m sanskrit_engine.reference_backend verify
python -m sanskrit_engine.reference_backend rule 3.2.1
python -m sanskrit_engine.reference_backend rule 2.2.24
python -m unittest discover -s tests -q
```

The Rust replay process accepts a line-delimited JSON request with
`kind`, typed `args` and boolean `options` (`chandasi`, `svaras`, `nlp`).
It deserializes the actual upstream argument types and runs the public
derivation API. It uses no cache of stored outputs. The Python bridge
checks the executable's protocol/version, is explicit opt-in, and fails
closed when the executable is absent. The source tag is verified at build
time by the archive hash; the executable signature itself is not a
cryptographic binary attestation. The Rust request format is tied to
that source version and should be used with trusted inputs. No general
sentence segmentation or semantic inference is implied.

The Python-only verification mode continues to work:

```sh
python -m sanskrit_engine.reference_backend verify --backend python
```

Full verification requires both paths; `--backend rust` verifies only
the 834 Rust IDs. Install the executable before using rule queries whose
witness recipes have Rust types.

## Regenerate the extension

Use a fresh capture path (the capture file is append-only). The following
commands reproduce this survey starting from the v0.22.0 witness data.
Keep the old data in a separate directory and write the extension to a
new destination; do not reset the current ledger.

```sh
(
 cd /tmp/vidyut-replay/vidyut-py-0.4.0
 KHAGOLA_TRACE_CAPTURE=/tmp/vidyut-capture.jsonl CARGO_PROFILE_RELEASE_DEBUG=0 \
   cargo +1.85.1 test -p vidyut-prakriya --test integration --release --locked -- --test-threads=1 \
   > /tmp/vidyut-test.log 2>&1
)
PYTHONPATH=. python tools/extend_rust_witnesses.py \
 /tmp/vidyut-replay/vidyut-py-0.4.0/vidyut-prakriya/data/sutrapatha.tsv \
 /tmp/vidyut-capture.jsonl /tmp/vidyut-test.log \
 /path/to/v0.22.0/data /tmp/extended-witnesses
```

The [per-sūtra ledger](RULE_COVERAGE.tsv) now distinguishes the two
reference interfaces. The [remaining-rule audit](REMAINING_RULES.tsv)
has all 2,226 remaining IDs, separate from the mapped records.

## Tests and runtime

Local on 2026-12-25, Python 3.12.16, Linux x86-64:

| Verification mode | Result |
|---|---:|
| Full Khagola suite with Rust and Python | 146 passed |
| Python only (Rust absent) | 143 passed, 3 skipped |
| Neither optional dependency | 139 passed, 7 skipped |
| Full rule verification | 1,711 rows / 1,174 requests |
| Term-changing rows (all reference) | 1,436 |
| Initial/unchanged rows (all reference) | 275 |

The five-repeat benchmark (`--iterations 1000 --repeats 5`) measured a
median **286.08 ms** for the entire 1,174-request replay and source/hash
validation suite (243.7 μs/request including verification). Single-form
benchmarks from the earlier native and Python reference paths are retained
in the benchmark tool; the Rust replay is a separate process, not a
native Khagola performance optimization. The elapsed build and startup
time is not included.

## Remaining work and the next batch

The separate audit scanned the original, uninstrumented tagged Rust
source for exact quoted numeric IDs and compared the two source texts for
all remaining entries:

| Remaining group | Count |
|---|---:|
| Exact source alignment | 2,022 |
| Source variant/missing | 204 |
| Exact alignment and quoted ID in upstream Rust source | 303 |
| Variant/missing and quoted ID in upstream Rust source | 103 |
| No exact quoted ID found in upstream Rust source | 1,820 |
| Observed text mismatch still unmapped (subset of 204) | 83 |

The quoted-ID scan is a search hint, not proof of implementation or
absence; a backend can generate rule identifiers dynamically. The next
run must target those 303 aligned IDs with additional derivation probes,
reconcile textual variants independently, and extend native rules or
other authenticated execution support for rules not available in the
current upstream implementation. Merely indexing code literals or
restating the sūtras must not count toward the 500-ID target.
