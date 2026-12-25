# Final-stage bounded native extension — 0.29.0

## Checkpoint

185 of the 257 previously unmapped catalogue IDs now have a tested native
mapping. The requested rate of 500 is no longer mathematically possible in
a single run of this catalogue; 72 remain unresolved and are not counted.
Native execution and reference replay remain separate.

| Adhyāya | Newly mapped | Still unmapped |
|---|---:|---:|
| 1 | 10 | 6 |
| 2 | 9 | 2 |
| 3 | 35 | 14 |
| 4 | 26 | 6 |
| 5 | 17 | 14 |
| 6 | 42 | 13 |
| 7 | 25 | 10 |
| 8 | 21 | 7 |
| Total | 185 | 72 |

The combined union is 3,911 / 3,983 (98.19%): 1,872 bounded native
mappings, 2,088 reference IDs, and 49 overlaps. 2,111 lack native
handlers. These counts describe mapped IDs, not complete rule semantics
or arbitrary end-to-end derivation.

## Source evidence

| Family | Included | Normalized exact | Reviewed variant |
|---|---:|---:|---:|
| Contextual proposals | 158 | 93 | 65 |
| Source-listed scope instructions | 18 | 16 | 2 |
| Metarule operations | 9 | 8 | 1 |
| Total | 185 | 117 | 68 |

Every new ID has its catalogue text, witness heading, collation note,
and executable instruction in the following tables:

- [Contextual rules and contrast fixtures](../sanskrit_engine/data/context_proposals_029.tsv)
- [Explicit scope memberships](../sanskrit_engine/data/scope_bindings_029.tsv)
- [Metarules](../sanskrit_engine/data/meta_029.tsv)

Primary digital witnesses: [pinned Sanskrit source repository, revision
5c9491ee9f30ebc263ef405e30194688aa532085](https://github.com/sanskrit/ashtadhyayi/tree/5c9491ee9f30ebc263ef405e30194688aa532085).
The paths follow `vAsu-summary/pada-X.Y/X.Y.Z.md` and
`adhikara/pada-X.Y/X.Y.Z.txt`.

For selected empty or contradictory Vasu entries, the
[Kāśikāvṛtti digital transcription](https://gretil.sub.uni-goettingen.de/gretil/1_sanskr/6_sastra/1_gram/jvkasipu.htm)
is identified by JKv rule and line range in the collation column.
Only classical headings normalized for comparison and bounded operative
interpretations are recorded; the modern transcription commentary is
not copied. This is digital-source alignment, not independent
manuscript authentication. Reviewed variants preserve the shared
operative branch, and unresolved readings remain pending.

## Executable operations

- Affix selection, substitution, augments, elision, morphological features,
  lexical exception forms, compound designation and prohibition.
- Segment rewriting, final-vowel-and-following-segments (ṭi) substitution,
  vowel-junction rewrites, reduplication and independently supplied
  corresponding masculine forms.
- Accent coordinates, context-relative ordinary mora view, pluta and
  diphthong component positions, and optional visarga place variants.
  These are typed instructional events, not synthesized speech.
- Inherited scope edges: explicit per-rule membership from the pinned
  adhikāra witness, indexed by target ID. Missing edges are not treated
  as proof of exclusion in another textual tradition.
- Original-vowel views for preceding operations and exceptions
  (1.1.57–59), dual edge designation and joint-substitute visibility
  (6.1.85–86), final-n visibility (8.2.2), mu visibility (8.2.3),
  and school-specific dependent svarita blocking (8.4.67).

These are bounded contexts and proposals, not a complete rule scheduler.
Affix license, semantic roles, school, accent sequence, and choice among
competing proposals may need to be provided by the caller. Intermediate
instructional symbols are not necessarily surface spellings. Optional
branches are not automatically resolved. The test contexts intentionally
include synthetic contrasts and are not a corpus of attested word forms.

## Verification and benchmark

- 190 local tests passed; zero failures or skips; 26.545 seconds on the
  execution host, with Python, tagged Rust, current Rust and JVM
  reference replay configured. The JVM replay subset also reported
  245 successful tests.
- 316 positive/negative contextual contrasts, all 18 scope membership
  sets checked inside/outside, and direct metarule assertions.
- Catalogue text alignment, distinct IDs, absence of overlap with
  previous reference mappings, and presence in the coverage map tested.

```sh
python -m unittest discover -s tests -q
python -m sanskrit_engine.catalogue coverage
python -m sanskrit_engine.catalogue coverage --all > docs/RULE_COVERAGE.tsv
PYTHONPATH=. python benchmarks/bench_context_proposals_029.py --iterations 250 --repeats 5
```

Local proposal/lookup microbenchmark, Python 3.12.16, Linux x86-64,
five repeats, eight contexts per iteration, warmed lookup:

| Operation | Median per context | Min | Max | Events per eight contexts |
|---|---:|---:|---:|---:|
| Scan 158 contextual instructions | 254.143 μs | 211.856 μs | 269.877 μs | 9 |
| Lookup indexed scope bindings | 219.0 ns | 175.6 ns | 239.8 ns | 19 |

This measures only local explicit-context proposal scanning and lookup,
not Sanskrit derivation throughput or hardware performance. The
benchmark was run during the reference regression and can be affected
by concurrent CPU activity; no speedup claim is made.

## Remaining work

The regenerated [remaining-rule ledger](REMAINING_RULES.tsv) lists 72 IDs:
55 aligned to the available upstream source and 17 not aligned. The
upstream code quotes 13 of those IDs, but quotation is neither native
execution nor a replayable trace. Seven observed trace mismatches remain.
Complete the remaining source-dependent, philosophical, lexical,
school-specific, and Vedic rules with checked rule-specific semantics or
trace evidence. In particular, rules that are objections or arguments
about grammatical theory must not be misrepresented as production rules.
