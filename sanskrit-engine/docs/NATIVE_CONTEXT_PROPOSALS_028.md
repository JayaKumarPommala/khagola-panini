# Native phonological, scope and metarule extension — 0.28.0

## Checkpoint

371 previously unmapped Aṣṭādhyāyī IDs have a bounded executable native
mapping. This is below the requested 500 per run. The reasons are unresolved
edition readings, portions of a rule requiring additional source context,
and rule-specific exceptions that cannot be faithfully executed by a
generic operation. No merely indexed rows were counted.

| Adhyāya | Newly mapped | Still unmapped |
|---|---:|---:|
| 1 | 14 | 16 |
| 2 | 14 | 11 |
| 3 | 30 | 49 |
| 4 | 16 | 32 |
| 5 | 10 | 31 |
| 6 | 181 | 55 |
| 7 | 61 | 35 |
| 8 | 45 | 28 |
| Total | 371 | 257 |

The union is 3,726 / 3,983 (93.55%); 1,687 native bounded mappings plus
2,088 separately replayable reference IDs, less 49 overlaps. 2,296 still
lack native handlers. Reference counts and stored requests were not changed.

## Source evidence

| Family | Included | NFC/layout exact | Reviewed variants |
|---|---:|---:|---:|
| Contextual proposals | 330 | 241 | 89 |
| Explicit scope ranges | 35 | 33 | 2 |
| Metarules | 6 | 4 | 2 |
| Total | 371 | 278 | 93 |

The three source tables store the pinned catalogue text, Vasu-summary
sūtra text, alignment status and collation note for every included ID:

- [Contextual proposals](../sanskrit_engine/data/context_proposals_028.tsv)
- [Scope bindings](../sanskrit_engine/data/scope_bindings_028.tsv)
- [Metarules](../sanskrit_engine/data/meta_028.tsv)

The source is the Sanskrit vṛtti and Vasu-summary material at
[revision 5c9491ee9f30ebc263ef405e30194688aa532085](https://github.com/sanskrit/ashtadhyayi/tree/5c9491ee9f30ebc263ef405e30194688aa532085/vAsu-summary).
For each ID X.Y.Z, the source file is
`vAsu-summary/pada-X.Y/X.Y.Z.md`. These are co-located digital witnesses,
not independent manuscript authentication. Variant cases are restricted
to shared operative readings, with any unresolved branch deferred.

## What executes

- Typed affix selection, elision, substitution, designation, prohibition,
  compound ordering and limited lexical substitutions.
- Unique phoneme-sequence replacement, explicit prefix/suffix segment
  addition, first or final vowel lengthening/shortening, first-vowel
  vṛddhi, one-vowel reduplication, and restricted vowel-junction operations.
- Vowel-coordinate accents, nasalization, and a bounded svarita transition.
  No missing lexical tone is fabricated.
- 35 inherited scope instructions from source-explicit ranges via
  `scope_bindings_028.inherited`. They return governing bindings and
  their source IDs; local exceptions/overrides are not inferred.
- Six metarule operations: ordered suP inventory selection, consecutive
  anudātta-to-ekaśruti, pre-udātta/svarita sannatara, bounded asiddhavat
  visibility, Tripādī visibility, and svarita-marked adhikāra recognition.

The supplied contexts are grammatical facts, not inferred output labels.
The new proposals return intermediate instructions or bounded forms,
not arbitrary connected derivations. Positive/negative fixtures exercise
one or more bounded branches of a rule. They are synthetic and do not
establish every lexical exception, Vedic recensional usage, or manuscript
reading. No global precedence or termination guarantee is claimed.

## Verification

`python -m unittest discover -s tests -q`, with Python Vidyut, both
pinned Rust replay bridges and PaniniVM configured: **185 passed**, no
skips reported by unittest (26.820 s). PaniniVM replay invocation also
reported 245 successful tests. The new suite performs 660 proposal
positive/negative contrasts, source and distinct-ID validation, range
start/end contrasts for all 35 bindings, direct metarule tests and
concrete phoneme/tone examples. The entire preceding regression suite
was rerun unchanged apart from updated coverage expectations.

## Benchmark

`PYTHONPATH=. python benchmarks/bench_context_proposals_028.py`.
Python 3.12.16, Linux x86-64, 8 fixed cases per operation, 250
iterations × 5 repeats. All result counts verified throughout.

| Operation | Median | Minimum | Maximum |
|---|---:|---:|---:|
| Scan 330 contextual proposals | 288.897 µs | 267.852 µs | 355.428 µs |
| Resolve 35 explicit scope ranges | 47.662 µs | 46.152 µs | 51.468 µs |

These are separate local operation timings, not end-to-end grammar
generation, a speedup comparison, or a CPU-cycle claim. No hardware
benchmark was run.

## Remaining work

[REMAINING_RULES.tsv](REMAINING_RULES.tsv) enumerates all 257 unmapped
IDs. Against the pinned current Rust source inventory, 215 are aligned
and 42 variant or missing; only 15 aligned IDs have quoted rule IDs.
A quote or matching source text is not execution evidence. Continue
with actual source-dependent handlers or replayable rule traces; retain
unresolved readings and exceptions in the ledger until verified.
