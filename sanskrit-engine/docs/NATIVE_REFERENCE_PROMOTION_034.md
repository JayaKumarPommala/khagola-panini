# Native reference promotion — 0.34.0

Final Run 4 covers the exact 539 previously unmapped native IDs (6.4.112 through 8.4.65 with previously mapped IDs excluded). The frozen Run 3 pending register provided the rule-specific qualifications and operations; no new research or reference trace replay. The pinned catalogue spelling is retained, and spelling differences from the saved ledger are recorded rather than changed.

| Pāda | New bounded mappings |
|---|---:|
| 6.4 | 49 |
| 7.1 | 69 |
| 7.2 | 103 |
| 7.3 | 77 |
| 7.4 | 76 |
| 8.1 | 4 |
| 8.2 | 57 |
| 8.3 | 62 |
| 8.4 | 42 |
| Total | 539 |

Native bounded registrations: **3,983/3,983**; reference-only backlog: **0**. Four runs promoted 2,039 distinct IDs. The 2,088 reference witnesses and 480 text-alignment flags are unchanged.

## Execution contract

`propose_native_034(GrammarContext(...), rule_id=...)` emits local, evidence-labelled events using explicit lexical, morphological, phonological, semantic and visibility facts. Phoneme-coordinate operations include guṇa, vṛddhi, num insertion, ṭi deletion, pronoun substitution, reduplicate-local changes, and selected Tripādī operations. Technical marker-bearing augments and substitutions use the established instructions. Operations needing constituent ownership or coordinates not in the context emit structural instructions rather than fabricating a surface form.

```python
from sanskrit_engine import GrammarContext, propose_native_034
c = GrammarContext("भू", tag=frozenset({"sarva_or_ardhadhatuka"}), evidence="qualified affix")
assert propose_native_034(c, rule_id="7.3.84")[0].stem == "भो"
```

## Verification and remaining work

220 unit tests discovered: 209 passed, 11 optional reference-backend tests skipped, zero failures. The final batch exercises all 539 primary guard/action contracts, missing facts, individual tag removal, event provenance and segment round trips. Independent manually authored representative examples test selected rules; synthetic guard fixtures do not prove linguistic correctness. The mapping count is not a claim that the 3,983 rules are fully composed, that all alternative or exceptional interpretations are encoded, or that all grammatical tags can be inferred automatically. Remaining engineering includes structural instruction interpretation, scope/precedence/visibility scheduling (especially Tripādī), full lexical classes, contextual branches, independent end-to-end derivation regression and reference backend verification. Text alignment and research authentication remain separate.
