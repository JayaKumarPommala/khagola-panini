# Native reference promotion — 0.33.0

Run 3 continues the frozen E3-3983-D1061 research backlog at 5.2.33 through 6.4.111, adding exactly 500 previously reference-only IDs and 34 additional guarded branches. No reference replay or source research was performed to implement these branches.

| Pāda | Newly native IDs |
|---|---:|
| 5.2 | 59 |
| 5.3 | 63 |
| 5.4 | 117 |
| 6.1 | 101 |
| 6.2 | 4 |
| 6.3 | 71 |
| 6.4 | 85 |
| Total | 500 |

Native mappings: 3,444 of 3,983; 539 reference-only. Chapters 1–5 have at least one native mapped proposal per ID. Next pending ID: 6.4.112.

## Operations

The typed local dispatcher retains the existing GrammarContext and Event types. It adds coordinate-based segment operations for applicable sandhi, boundary merging, vowel length, deletion, yaṇ, samprasāraṇa, accent, and an initial reduplication-copy proposal; instructions for marker-bearing augments and substitutions retain their identity. Affix and compound operations reuse the existing typed instruction set. The input stem for a compound-member operation is the affected member. Right context is the actual neighboring segment string. Lexical, affix, register and semantic classifications are explicitly supplied, not derived automatically.

```python
from sanskrit_engine import GrammarContext, propose_native_033
c = GrammarContext("देव", right="एव", tag=frozenset({"samhita"}), evidence="vowel junction")
assert propose_native_033(c, rule_id="6.1.88")[0].stem == "देवैव"
```

## Limits and verification

A native mapping means at least one bounded branch or typed local grammatical instruction. It does not mean that every lexical class or interpretation is implemented, that the full derivation will automatically select that branch, or that every technical marker is realized as a surface form. The initial reduplication operation copies a bounded segment and does not claim completion of subsequent abhyāsa transformations. Samprasāraṇa and accent instructions are local and not global conflict resolution. No changes to the frozen textual flags or reference witnesses.

217 tests discovered, 206 passed, 11 optional reference-backed tests skipped, zero failures. All 500 primary and 34 additional branches exercise positive guards, missing-context rejection, required tag checks, event shape and declared output parameters; representative hand-authored checks cover sandhi and morphological operations. These software contracts do not establish comprehensive independent linguistic correctness. Full derivational composition, precedence, exceptions, broader lexical class membership and independent equivalence remain pending.
