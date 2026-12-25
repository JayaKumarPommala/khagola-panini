# Pāṇini reference mapping — 0.24.0

Checkpoint: 2026-12-25. This batch adds **273 executable reference
witnesses**, not native handlers. It falls short of the requested 500
new-ID target; no placeholder mappings were added to meet the quota.

| Metric | 0.23.0 | 0.24.0 |
|---|---:|---:|
| Pinned catalogue | 3,983 | 3,983 |
| Native bounded IDs | 95 | 95 |
| Python 0.4.0 reference IDs | 877 | 877 |
| Tagged Rust reference IDs | 834 | 834 |
| Current Rust revision reference IDs | 0 | 273 |
| Total reference IDs | 1,711 | 1,984 |
| Native/reference overlap | 49 | 49 |
| Combined unique IDs | 1,757 | 2,030 |
| Combined coverage | 44.11% | 50.97% |
| Without either mapping | 2,226 | 1,953 |

The 273 new rows are supported by 222 new typed input recipes. All replay
with an exact branch hash and step. 218 have a visible term-list change,
55 report initial or unchanged terms; a designation or other event may
change hidden state rather than the surface term. 228 have exact normalized
sūtra text and 45 are explicitly adjudicated orthographic pairs. All 1,711
previous reference rows and their 1,174 input recipes remain unchanged.

## Pinned engine and testing

- [Vidyut upstream revision](https://github.com/ambuda-org/vidyut/tree/b93b06f6e82f3205fa0ab7a3fc648171616a7fe6):
  `b93b06f6e82f3205fa0ab7a3fc648171616a7fe6`.
- Archive SHA-256:
  `111f6883da1e421b5e190e7f458bea7271a6c0fd29898565eb8b4df438641cde`.
- Sūtrapāṭha SHA-256:
  `f2ff798707e8b8ea20dd5cf20a7bbcc4b849f0ab4d726a0a4af890ef87b7e87c`.
- Dhātupāṭha SHA-256:
  `bb2013ead0ea536dc7f887164c385c703cb0014ccf6e5af35b87e6d3049ba380`.
- Rust 1.85.1, protocol 2. Tagged protocol 1 and Python 0.4.0 remain
  available; the typed request version and executable signature must match.
- 3,456 upstream tests passed, zero failed, 118 ignored. 16,887
  passing-test trace records captured.
- Lexical/semantic taddhita probe: 960,865 successful requests (including
  valid empty derivation sets), 29 rejected, 37 novel observed IDs.
- Additional gati, Vedic kṛt, feminine and inflection probe: 287,860
  successful requests, 14 novel observed IDs. One ID overlapped the first
  probe. The probes are generated input requests, not independent golden
  linguistics fixtures. Only matching live replay traces were counted.
- 50 novel probe trace records were fed to the selection procedure;
  45 selected witness recipes came from probes and 177 from upstream tests.
- 151 local tests passed with all three interfaces configured; 1,984
  reference rules across 1,396 recipes replayed successfully.
- Full combined source/trace verification median 341.86 ms (five local
  repeats, including bridge initialization and shutdown). This is an audit
  workload, not a measure of individual derivation throughput.

The 45 variant rows in `sanskrit_engine/data/source_collation.tsv` preserve
both specific SLP1 readings and a reason (avagraha, homorganic nasal,
consonant gemination, editorial punctuation or ordinary visarga junction).
The gate first checks exact normalized equality; otherwise only the
explicit triple of rule ID, catalogue reading and upstream reading is
accepted. This is a local comparison of the two pinned digital texts,
not an independent critical-edition or commentary adjudication. No blanket
fuzzy equivalence, no missing clauses, no substantive reading changes, and
no non-Aṣṭādhyāyī labels are counted. The previous 3,983-text catalogue
remains byte-identical.

## Reproduction

From `sanskrit-engine/`, with the optional Python reference installed:

```sh
curl -fL https://codeload.github.com/ambuda-org/vidyut/tar.gz/b93b06f6e82f3205fa0ab7a3fc648171616a7fe6 -o /tmp/vidyut-current.tar.gz
python tools/prepare_vidyut_current.py /tmp/vidyut-current.tar.gz /tmp/current-vidyut
cd /tmp/current-vidyut/vidyut-b93b06f6e82f3205fa0ab7a3fc648171616a7fe6
CARGO_PROFILE_RELEASE_DEBUG=0 cargo +1.85.1 build -p vidyut-prakriya --example khagola_replay --release --locked
export KHAGOLA_VIDYUT_CURRENT_REPLAY="$PWD/target/release/examples/khagola_replay"
KHAGOLA_TRACE_CAPTURE=/tmp/current-capture.jsonl cargo +1.85.1 test -p vidyut-prakriya --test integration --release --locked -- --test-threads=1 > /tmp/current-tests.log 2>&1
```

Return to the engine directory; with the older binary configured as described
in [RUST_REFERENCE_BACKEND.md](RUST_REFERENCE_BACKEND.md):

```sh
python -m sanskrit_engine.reference_backend verify --backend rust_current
python -m sanskrit_engine.reference_backend verify
python -m unittest discover -s tests -q
python -m sanskrit_engine.catalogue coverage --all > docs/RULE_COVERAGE.tsv
```

To reproduce the discovery survey, use the v0.23.0 baseline witness data
and the new scripts with the clean source directory. Run
`tools/survey_vidyut_current.py` (once normally, once with `--extra`)
with `--previous /tmp/current-capture.jsonl`, then invoke
`tools/extend_rust_witnesses.py --current --probes <probe files>` with the
pinned sūtra table, captured passing-test log and baseline/output directories.
Set `PYTHONPATH=.` for standalone tools. The append stage verifies live
execution and preserves old witnesses. The current ledger already records
the selected recipe, upstream test name or probe identifier, rule ID,
surface, step index and branch digest.

## Remaining work

See [REMAINING_RULES.tsv](REMAINING_RULES.tsv), regenerated against this
pinned revision. Of 1,953 pending IDs, 1,794 have exact normalized text
and 159 differ or are missing in the upstream table. 299 have a quoted
numeric ID somewhere in upstream source (228 exact-text, 71 variant or
missing); 1,654 have no such exact quoted occurrence. These are static
search hints, not evidence of implementation. Additional verified
coverage now requires targeted conditions, source collation or genuine
native rule implementation; broad sweeps cannot establish absent rules.
There are still 3,888 IDs without native handlers.
