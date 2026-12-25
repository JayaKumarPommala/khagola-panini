# Native verbal, compound and phonological rule proposals — 0.27.0

## Scope and evidence

This release maps **525 previously unmapped IDs** through the new native
`context_proposals.propose` evaluator. This is the second consecutive
checkpoint meeting the 500-ID target. The separately replayable
reference lane is unchanged.

| Adhyāya | New IDs |
|---|---:|
| 1 | 67 |
| 2 | 86 |
| 3 | 184 |
| 4 | 42 |
| 5 | 24 |
| 8 | 122 |
| Total | 525 |

Combined coverage is 3,355 / 3,983 (84.23%), 628 pending.
1,316 IDs have bounded native handlers; 2,088 have reference witnesses,
49 overlap. 2,667 IDs still lack native handlers.

Each row in [the rule/fixture table](../sanskrit_engine/data/context_proposals_027.tsv)
contains the exact pinned catalogue text, independently stored commentary
sūtra text, an explicit guard, operation, positive and negative context,
source alignment category and collation note. Commentary source is the
Sanskrit vṛtti and explanatory Vasu summary at the same
[pinned repository revision](https://github.com/sanskrit/ashtadhyayi/tree/5c9491ee9f30ebc263ef405e30194688aa532085/vAsu-summary)
used in 0.26.0. For rule ID X.Y.Z, the source path is
`vAsu-summary/pada-X.Y/X.Y.Z.md`. The catalogue is the original
checksum-verified 3,983-row transcription.

433 included rows match after Unicode NFC and layout normalization;
92 have documented explicitly reviewed variants. These include spelling,
punctuation, sandhi, some extra connective particles, and shared bounded
lexical branches where the other source reading differs. 53 additional
candidate rows were excluded for unresolved textual alignment. Other
proposed rows were excluded while narrowing implementation scope.
These are co-located digital witnesses; they do not independently
authenticate every manuscript reading or example.

## Native execution model

The immutable input context contains a stem, root, prefix, upapada,
compound members, relation, grammatical features, case, existing/next
affix, register, tense, voice, particle, position, school, explicit
lexical/morphological tags and optional vowel-coordinate tones.
The guard language uses conjunction, equality/set membership, and
inequality; phonological predicates evaluate actual parsed segments.
Missing scalar data cannot fulfill an inequality. Distinct meaning,
register and lexical class information is supplied by the caller.

Operations return rule-tagged proposals (not a complete derivation):

| Family | Actual result |
|---|---|
| Affix | Select or replace instructional affix, elide it with named marker, add augment, or block a candidate |
| Grammatical features | Designation, voice, gender, number or narrowly scoped constraint |
| Compound | Candidate compound type and member tuple; member reordering, ekāśeṣa retention, or second member deletion |
| Phonology | First, final or penultimate phoneme replacement, fixed stem, or vowel-coordinate truncation |
| Accent | Vowel-index tone assignments, preservation of supplied lexical tones, target-affix tone, vowel nasalization |
| Pluta | Explicit three-mora length and tone on the specified vowel(s) |
| Repetition | Two copies of the supplied word |

The special instructional symbol `RU` is specifically distinguished
from a realizable surface phoneme; a result containing it has no surface
string. Retention of tones cannot fabricate missing lexical accent.
Competing proposals remain distinct and optional proposals are marked.
All contextual operations are bounded; lexical/gana membership and
semantic judgments must be supplied. There is no automatic global
precedence, anuvṛtti inference, or arbitrary whole-word derivation.
Rules that only impose scope/constraints have bounded directive
outputs, not a claim that the entire scope mechanism is implemented.

## Examples

```python
from sanskrit_engine.context_proposals import Context, propose
ctx = Context("गम्", root="गम्", time="present",
              tag=frozenset({"verbal_root"}), evidence="present action")
assert any(p.rule == "3.2.123" and p.affix == "लट्" for p in propose(ctx))

ctx = Context("राम", left="राम", right="हरि", kind="dvandva",
              ltag=frozenset({"non_ghi"}), rtag=frozenset({"ghi"}),
              evidence="घिसंज्ञा supplied for हरि")
assert any(p.rule == "2.2.32" and p.members == ("हरि", "राम")
           for p in propose(ctx))

ctx = Context("राम", rel="address_distance",
              tag=frozenset({"sentence_final"}), evidence="distant call")
assert any(p.rule == "8.2.84" and p.moras == ((1,3),)
           for p in propose(ctx))

ctx = Context("सङ्ग", left="अङ्गुलि", kind="tatpurusa",
              evidence="given compound members")
assert any(p.rule == "8.3.80" and p.stem == "षङ्ग" for p in propose(ctx))
```

## Tests and timing

All 525 mapped rows have stored positive and negative typed contexts
(1,050 rule-context checks), executed by the full evaluator. The tests
check morpheme prescriptions, phoneme changes, actual ordering and
repetition results, valid accent coordinates and pluta durations, and
source/coverage distinctness. The rule-specific fixtures are
deterministic synthetic tests of the curated interpretations, not
independent corpus or manuscript attestations of each of the 525 IDs.
Selected concrete operations also have separately authored examples.

180 local regression tests passed with all four reference interfaces
configured, in 25.811 s; the PaniniVM replay reported 245 successful
JUnit tests, zero failures. Neither inherited backend coverage nor native
overlap changed. The [full coverage ledger](RULE_COVERAGE.tsv) and
[remaining-ID audit](REMAINING_RULES.tsv) are regenerated.

Benchmark: Python 3.12.16, Linux x86-64, 525 rule rows, eight warm
preconstructed contexts, 250 rounds per repeat, five repeats. Median
351.01 µs per context (313.16–359.69 µs range). Each round produced
eight proposals. This measures the complete contextual scan and output
construction, not an optimized compiled engine or full derivation.
Reproduce with `PYTHONPATH=. python benchmarks/bench_context_proposals.py`.
