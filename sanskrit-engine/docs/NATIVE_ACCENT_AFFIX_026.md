# Native affix and compound-accent proposals — 0.26.0

## Scope and source

This checkpoint adds **569 previously unmapped Aṣṭādhyāyī IDs**:
390 affix prescriptions (4.1–5.4) and 179 compound-accent proposals
(6.2). These are bounded native operations, not end-to-end derivations.
The separate optional reference backends are unchanged. The union is
2,830 / 3,983 (71.05%); 1,153 IDs remain without either mapping.

The exact catalogue text is retained. Interpretations were manually curated
using the Sanskrit vṛtti and its explanatory Vasu summary in the
[pinned commentary files](https://github.com/sanskrit/ashtadhyayi/tree/5c9491ee9f30ebc263ef405e30194688aa532085/vAsu-summary)
at revision `5c9491ee9f30ebc263ef405e30194688aa532085`.
The [native evidence table](../sanskrit_engine/data/native_extension_026.tsv)
records each catalogue ID, exact text, separate commentary sūtra text,
source alignment, variant explanation, source location and fixture table.
499 match after NFC and layout normalization only; 70 retain explicitly
collated variants (including one parenthetical inherited affix).
28 candidates with unresolved textual differences were not counted.
The two sources are co-located digital witnesses, not independent manuscript
authentication. No modern translation prose is included. These operations
still need a separate philological review of all conditions and exceptions.

| Pāda | New bounded IDs |
|---|---:|
| 4.1 | 57 |
| 4.2 | 56 |
| 4.3 | 61 |
| 4.4 | 36 |
| 5.1 | 58 |
| 5.2 | 45 |
| 5.3 | 42 |
| 5.4 | 35 |
| 6.2 | 179 |

## Representation

- `affix_licensing.Context` holds the actual stem, semantic relation,
  case, compound type, gender, register, members, root, previously
  introduced and upcoming affixes, plus explicit classified lexical facts.
  `Prescription` returns the specific rule ID, action, stem, selected
  affix, augment or elision and evidence.
- `compound_accent.Compound` takes segmented members, original vowel
  tones, compound type, relation, register and lexical/morphological facts.
  `Proposal` returns pre-sandhi member-relative vowel coordinates,
  explicit prohibition or optional deferral.
- Data tables use OR (`|`), conjunction (`;`), equality against a
  set of listed alternatives (`=`) and inequality (`!=`).
  A tag is a caller-provided grammatical fact; a row without that fact
  cannot infer it merely from the written stem. Optional and competing
  proposals are retained rather than automatically ordered.
- The affix table can select, prohibit, elide or replace an existing
  instructional affix; substitute a stem or final phoneme; emit a fixed
  form; or prescribe a combined operation. The result is an instruction
  for a derivation rather than an already inflected final form.
- Accents can retain supplied lexical tones or prescribe initial, final
  or penultimate udātta positions. Unknown lexical tones are not invented.
  Compound and affix contexts must be supplied explicitly. The engine
  does not currently infer semantic classes, build an arbitrary complete
  derivation, resolve all applicable rules, or transfer all pre-sandhi
  accent coordinates through later operations.

## Examples

```python
from sanskrit_engine.affix_licensing import Context, propose
p = propose(Context("कलि", "saman_seen", case="instrumental",
                    evidence="4.2.8: specified instrumental construction"))
assert any(x.rule == "4.2.8" and x.affix == "ढक्" for x in p)
# The same stem in a genitive construction does not trigger 4.2.8.

from sanskrit_engine.compound_accent import Compound, Member, propose
p = propose(Compound(
    Member("पीत", ((1, "svarita"),)),
    Member("अम्बर", ((0, "udātta"),)),
    "bahuvrihi", evidence="6.2.1: given original tones"))
assert any(x.rule == "6.2.1" and x.accents == (("L",1,"svarita"),)
           for x in p)
```

Other source-specific checks include 4.1.33 (pati before ṅīp in the
specified sacrificial relationship), 5.1.125 (yat plus n deletion in
the stated stena construction), 6.2.20 (optional accent retention for
bhuvana with pati), and 6.2.93 (final tone on sarva).

## Verification and measurement

Each of the 569 rows has at least one positive execution and one
contrasting nonexecution test. Tests check the actual typed outputs,
including selected morphemes, substitutions, elisions, accent coordinates,
optional deferrals and prohibitions. A separate ledger test checks the
source text, source alignment flags, distinctness and lack of overlap
with either reference lane. These are primarily bounded implementation
fixtures: they check the curated interpretation and implementation, not
independent attestation of every lexical example, all alternative guard
branches or all linguistic uses.

176 local regression tests passed with Python, both Rust and PaniniVM
reference interfaces configured (23.782 s). The PaniniVM replay also
reported 245 upstream JUnit tests executed, all successful. The
[per-ID coverage](RULE_COVERAGE.tsv) and
[remaining-ID audit](REMAINING_RULES.tsv) are regenerated.

The full native proposal scan was measured with Python 3.12.16,
Linux x86-64, four preconstructed contexts per evaluator, 250 rounds
per repeat, five repeats, with rule data warmed up. Median per context:

| Evaluator | Rule rows | Median | Range across repeats |
|---|---:|---:|---:|
| Affix | 390 | 451.91 µs | 434.22–502.06 µs |
| Compound accent | 179 | 235.87 µs | 228.15–326.30 µs |

This measures the current linear scan, guard evaluation and proposal
construction; not a comparison with a full derivation or an optimized
bit engine. Reproduce with
`PYTHONPATH=. python benchmarks/bench_native_proposals.py`.
