# Catalogue mapping completion — 0.30.0

## Checkpoint

All 72 of the previously unmapped IDs now have bounded native mappings.
The fixed catalogue has **3,983 entries, 3,983 mapped IDs, zero unmapped
IDs**. The 500-ID target cannot apply to the final 72 entries. No new
reference IDs were added in this checkpoint.

| Adhyāya | New IDs | Native | Reference | Union | Unmapped |
|---|---:|---:|---:|---:|---:|
| 1 | 6 | 212 | 152 | 351 | 0 |
| 2 | 2 | 181 | 87 | 268 | 0 |
| 3 | 14 | 263 | 368 | 631 | 0 |
| 4 | 6 | 300 | 335 | 635 | 0 |
| 5 | 14 | 245 | 310 | 555 | 0 |
| 6 | 13 | 426 | 321 | 736 | 0 |
| 7 | 10 | 113 | 342 | 438 | 0 |
| 8 | 7 | 204 | 173 | 369 | 0 |
| **Total** | **72** | **1,944** | **2,088** | **3,983** | **0** |

Native-only 1,895; reference-only 2,039; both 49. Reference execution
consists of 877 Python Vidyut, 834 tagged Rust Vidyut, 273 current Rust
Vidyut, and 104 PaniniVM IDs. 1,654 reference IDs have visible term
changes; the other reference traces have validated instructional events.
Counting every ID once, not every backend occurrence, is the completion
criterion. This is a mapping milestone, **not** a claim that all rules
are fully implemented natively or that arbitrary Sanskrit derivations
are correct.

## Evidence

| Family | New | Normalized exact | Reviewed variant |
|---|---:|---:|---:|
| Contextual proposals | 59 | 44 | 15 |
| Grammatical reasoning/metarules | 13 | 12 | 1 |
| Total | 72 | 56 | 16 |

Each new mapping preserves the checksum-pinned catalogue text, the
compared heading, reference location, and explicit collation note.
The 59 contextual rows also include a positive context, negative context
and independently specified expected event fields. The 13 remaining
reasoning functions have separate positive and negative assertions.

- [Contextual source alignments, guards and examples](../sanskrit_engine/data/context_proposals_030.tsv)
- [Metarule source alignments](../sanskrit_engine/data/meta_030.tsv)
- [Regression tests](../tests/test_context_proposals_030.py)
- [Full ID ledger](RULE_COVERAGE.tsv)
- [Remaining-rule ledger](REMAINING_RULES.tsv) (header only)

The textual basis is the
[pinned catalogue](https://github.com/sanskrit/ashtadhyayi/tree/5c9491ee9f30ebc263ef405e30194688aa532085),
[Vasu headings and commentarial summaries](https://github.com/sanskrit/ashtadhyayi/tree/5c9491ee9f30ebc263ef405e30194688aa532085/vAsu-summary),
and the [Kāśikāvṛtti transcription](https://gretil.sub.uni-goettingen.de/gretil/1_sanskr/6_sastra/1_gram/jvkasipu.htm).
The source tables record line ranges. Unchanged catalogue spellings
are preserved, including variants that differ meaningfully from the
commentarial reading. In particular, 7.2.54 is mapped for the
commentary's विमोहने (not the catalogue's विमोचने); the
[Sanskrit Documents heading and Kāśikā gloss](https://sanskritdocuments.org/learning_tools/ashtadhyayi/vyakhya/7/7.2.54.htm)
independently document this discrepancy. Similarly, the source for
8.3.99 prescribes ए, rather than the catalogue's ऐ, as corroborated
by [the Kāśikā and Kaumudī heading and examples](https://sanskritvidya.com/panini/8/3/99).
These are reviewed alternative readings linked by their rule ID, not
proof that the catalogue's variant is semantically interchangeable.
Independent critical-edition and manuscript adjudication remain open.

## Implemented

The contextual module proposes explicit affix choices, substitutions,
elisions, alternate accent positions, joint suffix-and-phoneme edits,
conditional lexical rewrites, and retained candidates. All inputs are
typed; semantic class, grammatical register, lexical accent and prior
affix context may need to be supplied. It returns localized instructions,
not necessarily final word forms.

The final 13 are separately implemented in `meta_030.py`: conventional
nominal features (1.2.53), direct naming instead of invented taddhita
and lup (1.2.54), the etymological-necessity counterexample (1.2.55),
usage-based semantic referents (1.2.56), usage-based temporal and
subordinate meaning (1.2.57), optional singular treatment of a retained
neuter form (1.2.69), inherited neuter domain with exclusions (2.4.19),
relative temporal licensing (3.4.1), repeated root selection (3.4.4),
common root selection for explicitly known coordinated actions (3.4.5),
Uṇādi role eligibility (3.4.75), restricted Vedic prokta sense (4.2.66),
and source-affix-origin-sensitive tadrāja designation (5.3.119).
The lexical lookups and semantic taxonomy are deliberately limited to
the supported source examples; they do not implement automatic semantic
inference or full lexicon knowledge.

## Verification

- 205 local tests, passed in 26.645 seconds with all four pinned reference
  interfaces configured; no skip/failure reported. The nested PaniniVM
  subset also reported 245 successful tests, zero skips or failures.
- 118 contextual positive/negative fixtures; 13 distinct metarule test
  methods, with explicit expected outputs and rejecting cases.
- Catalogue checksum, all 3,983 unique IDs, exact set-union, no overlap
  with prior mappings for the 72 new IDs, and heading alignment checked.
- Remaining-rule audit against the pinned current Rust source: zero rows
  beyond the TSV header.

Run from `sanskrit-engine/`:

```sh
python -m unittest discover -s tests -q
python -m sanskrit_engine.catalogue coverage
python -m sanskrit_engine.catalogue coverage --all > docs/RULE_COVERAGE.tsv
PYTHONPATH=. python benchmarks/bench_context_proposals_030.py --iterations 100 --repeats 5
```

Configure the pinned Python, Rust and JVM replay adapters as documented
in their respective reference reports for the complete replay suite.

## Benchmark

Python 3.12.16, Linux x86_64, five repeats, 100 rounds per repeat.
Separate timings; no bytecode instrumentation. Context scan includes
all 59 rows for each case, both positive and negative; 118 input contexts
per round. Metarule timing includes all 13 direct calls per round.

| Operation | Median ns/call | Min | Max |
|---|---:|---:|---:|
| Scan 59 contextual rows | 43,030.6 | 37,609.1 | 48,347.1 |
| Direct bounded metarule | 515.7 | 449.3 | 542.2 |

These are local microbenchmarks, not a speedup over other full
grammars or a claim of end-to-end performance.

## Remaining work outside the mapping milestone

2,039 IDs are reference-only. Native handlers are bounded and not
uniformly composable through a general scheduler. Unresolved
precedence, exception exhaustiveness, lexical semantics, complete
derivational paths, Vedic variants, and independent textual
authentication remain open. All 3,983 IDs have at least one bounded
handler or reference witness, so the unmapped-ID queue is closed.
