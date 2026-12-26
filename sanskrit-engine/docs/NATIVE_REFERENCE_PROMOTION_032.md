# Native reference promotion — 0.32.0

Run 2 continues the frozen E3-3983-D1061 backlog at 3.3.50 through 5.2.32. Exactly 500 distinct formerly reference-only IDs are now registered with independent bounded native proposals, including 90 additional guarded branches. No reference replay or new research was performed.

| Pāda | Newly native IDs |
|---|---:|
| 3.3 | 51 |
| 3.4 | 43 |
| 4.1 | 83 |
| 4.2 | 70 |
| 4.3 | 82 |
| 4.4 | 100 |
| 5.1 | 49 |
| 5.2 | 22 |
| Total | 500 |

Native 2,944 of 3,983; 1,039 reference-only. Chapters 1–4 have at least one native mapped proposal per ID. Next reference-only ID is 5.2.33 (see exact backlog).

## Semantics and limits

Data-driven typed local operations include affix selection and replacement, affix elision/augmentation, grammatical feature and scope proposals, blocking and stem/segment rewrites. GrammarContext supplies explicit semantic, lexical class, morphology and register facts (including gaṇa membership); the engine does not infer them. The 18 finite ending selections of 3.4.78 are represented as a guarded ordered table. Selected paired taddhita assignments use separate guarded branches, rather than their cross-product. The additional variants do not increase the unique-ID count.

Some rules currently implement only a narrow branch or emit a constraint/scope instruction for subsequent engine stages. Several augment or designation operations remain instructional rather than composed into surface words. No overall precedence, optional-branch resolution, arbitrary derivation completeness, collation closure, or field-wide independent linguistic equivalence is claimed. Research and reference witnesses remain unchanged.

```python
from sanskrit_engine import GrammarContext, propose_native_032
c = GrammarContext("अग्नि", rel="deity", evidence="deity relationship")
assert propose_native_032(c, rule_id="4.2.33")[0].affix == "ढक्"
```

## Verification

214 tests discovered; 203 passed, 11 optional reference-backed tests skipped, zero failures. Tests exercise all 500 primary guard contracts plus 90 variants, missing facts, exact ordered catalogue IDs, and representative concrete outputs. These are software contract tests, not a comprehensive independent linguistic audit. See native_032.tsv and native_032_variants.tsv; TSV includes pinned engine wording, saved conditions, operation and explicit text difference status.
