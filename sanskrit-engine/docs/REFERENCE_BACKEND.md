# Pāṇini reference execution and witness mapping (0.22.0)

This document records the first, Python-interface mapping milestone.
For the earlier v0.23.0 coverage and the tagged Rust replay setup see
[RUST_REFERENCE_BACKEND.md](RUST_REFERENCE_BACKEND.md). Counts below are historical.

## Scope and trust boundary

Two execution paths coexist. The original Khagola Python interpreter and its
95 bounded native rule mappings remain unchanged. A new opt-in adapter calls
Ambuda's Vidyut 0.4.0 (Rust via Python bindings). Its returned derivations retain
their original source, rule identifier and intermediate terms. This does not
convert Vidyut's implementation into Khagola's declarative VM or certify the
classical interpretation of every rule.

The source and license are [Vidyut, py-0.4.0](https://github.com/ambuda-org/vidyut/tree/py-0.4.0)
and [PyPI release](https://pypi.org/project/vidyut/0.4.0/). The upstream
[prakriyā data README](https://github.com/ambuda-org/vidyut/blob/py-0.4.0/vidyut-prakriya/data/README.md)
documents the Dhātupāṭha lineage, editorial processing, and MIT permission
for the data sourced from ashtadhyayi.com. See [license notice](THIRD_PARTY_VIDYUT.md).

## Use

From `sanskrit-engine/`:

```sh
python -m pip install '.[reference]'
python -m sanskrit_engine.reference_backend verify --backend python
python -m sanskrit_engine.reference_backend rule 3.1.68
python -m sanskrit_engine.reference_backend derive '{"kind":"tinanta","root":"BU","gana":"Bhvadi","lakara":"Lat","prayoga":"Kartari","purusha":"Prathama","vacana":"Eka"}'
python -m sanskrit_engine.catalogue coverage
```

```python
from sanskrit_engine.reference_backend import ReferenceEngine

ref = ReferenceEngine()
request = dict(kind="tinanta", root="BU", gana="Bhvadi",
               lakara="Lat", prayoga="Kartari",
               purusha="Prathama", vacana="Eka")
branches = ref.derive_for_rule("3.1.68", request)
assert {b.text for b in branches} == {"Bavati"}
assert all("3.1.68" in b.ashtadhyayi_rules for b in branches)
```

No request is sent to an online service. The installed package runs locally.
Without the optional package, the native engine and the mapping ledger are
still usable. Supported request shapes are `tinanta`, `subanta`, `krdanta`,
`taddhitanta` and `dhatu`, using SLP1. Requests contain explicit grammatical
features; they are not bare Sanskrit sentence parsing. A root's aupadeśika
spelling, gaṇa, applicable antargaṇa, prefixes and sanādi are passed directly.
The root ID is provenance rather than a lookup key. No automatic backend
fallback occurs. The reference adapter uses classical, non-Vedic options,
with accent output disabled and trace logging enabled.

A rule query runs a full derivation and filters its actual Aṣṭādhyāyī steps.
It does not execute an individual sūtra without prerequisites. If the rule
does not fire in the supplied request, no branch is returned. Without an
explicit request, the stored witness input is used and the derivation is
recomputed; stored output is never returned as a substitute for execution.

## Evidence model

The survey executed 193,454 requests across a pinned Dhātupāṭha (2,229
loaded entries), ten classical lakāras, nominal case/number cells,
primary and secondary derivations. 49,485 returned no derivation.
These are computational probes, not individually authenticated words.
The retained subset comprises 461 requests:

| Request type | Witness requests |
|---|---:|
| Finite verb (tiṅanta) | 159 |
| Nominal (subanta) | 52 |
| Primary derivation (kṛdanta) | 104 |
| Secondary derivation (taddhitānta) | 146 |
| Total | 461 |

For every reported rule ID we require:

1. Source type is Aṣṭādhyāyī, not a vārttika, Dhātupāṭha, or other text.
2. The identifier exists in the pinned 3,983-entry catalogue.
3. The two source texts match after Devanāgarī-to-SLP1 conversion and
   removal of whitespace and ZWJ/ZWNJ only; other spelling differences
   are not silently normalized.
4. Replaying the stored input produces a branch with the exact expected
   SHA-256 fingerprint, final surface and zero-based step index.
5. The step reports that rule ID. Term-list changes are distinguished
   from initial or unchanged steps, which may express designations,
   blocks or other non-surface effects.

The survey observed 54 additional IDs excluded for text discrepancies.
Full rule text equivalence, code semantics, grammatical licensing and
coverage of exceptions are not proven by replay. The backend may report
rule references that describe a condition rather than a transformation.
Only 729 of the 877 retained IDs have an observable change in the list
of intermediate terms. Of these, 689 are new relative to native coverage.
The remaining 148 are initial/unchanged-term events (139 new).
A term-list change is evidence of a change in the trace, not proof that
the named rule was fully or correctly implemented.

## Per-rule files

- `sanskrit_engine/data/reference_witnesses.json`: backend tag, source
  hashes, survey metadata and request recipes.
- `sanskrit_engine/data/reference_rules.tsv`: 877 rule-to-witness links,
  source wording in SLP1, step location, surface and branch hash.
- [RULE_COVERAGE.tsv](RULE_COVERAGE.tsv): native status and reference status
  in separate columns for every sūtra.

The combined total is 923 distinct bounded native or reference-witnessed
IDs (23.17% of 3,983); the two sets overlap in 49 IDs. 3,060 IDs lack either
mapping, while 3,888 still lack **native** handlers. No native handler count
is increased by an external trace observation.

## Reproduce the survey

Obtain the two source TSVs directly from the pinned release:

- [dhatupatha.tsv](https://raw.githubusercontent.com/ambuda-org/vidyut/py-0.4.0/vidyut-prakriya/data/dhatupatha.tsv)
- [sutrapatha.tsv](https://raw.githubusercontent.com/ambuda-org/vidyut/py-0.4.0/vidyut-prakriya/data/sutrapatha.tsv)

The survey script verifies exact SHA-256 before use. Preserve original line
endings. The smaller witness files retain the necessary root and sūtra
data; the full upstream tables are not vendored.

```sh
PYTHONPATH=. python tools/generate_reference_witnesses.py /path/to/source-tsvs /tmp/rebuilt-reference
python -m sanskrit_engine.reference_backend verify --backend python
python -m unittest discover -s tests -q
python benchmarks/bench_reference.py --iterations 10000 --repeats 5 --backend python
```

The existing NSU test fixtures provide an additional comparison independent
of the backend's own trace fixtures: all 54 verb cells and 23 of 24 rāma
nominal cells match the PDF transcription literally, and the remaining
cell preserves the already documented citation spelling distinction.
The accusative singular is रामम् in both engines and रामं in the PDF.

## Benchmark (local, 2026-12-25)

Python 3.12.16, Linux x86-64, five repeated runs of 10,000 requests per
single-form workload, median nanoseconds per request:

| Form | Native traced | Reference traced | Native/reference |
|---|---:|---:|---:|
| भवति | 191,000 | 37,213 | 5.13× |
| रामः | 95,019 | 25,938 | 3.66× |

Full verification of 461 witness requests and 877 rule-step records took
a median 97.76 ms per suite (212.1 μs per request including source and hash
verification). These are local warm-engine timings, not identical
internals: the two engines return different trace representations and
may use different caches. They are not evidence of a native optimizer
speedup, and no full-grammar speedup or accuracy claim is made.

## Completion boundary

Mapping the remaining 3,060 IDs through executable witnesses and replacing
external reference mappings with independent native rule implementations
are separate milestones. The retained traces can serve as regression
fixtures for that native work, but they do not automatically synthesize
the missing conditions, anuvṛtti, semantic licensing, optional paths,
precedence or textual adjudication.

For v0.24.0 and the additional pinned Rust revision see [current reference report](CURRENT_REFERENCE_BACKEND.md).
