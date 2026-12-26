# Native reference promotion — 0.31.0

Run 1: the first 500 reference-only rule IDs from the frozen E3-3983-D1061 research backlog, sorted numerically by chapter, pāda and sūtra: 1.1.11 through 3.3.49.

## Scope
- 500 new bounded, source-informed local proposal definitions; no external backend is invoked by their execution.
- All output operations run through typed guards and native proposal instructions. A lexical or morphological class and semantic restrictions may need an explicitly supplied fact in the existing GrammarContext. The caller supplies lexical identity and context; the engine does not infer these facts.
- A single bounded branch is sufficient for this coverage category. Other branches, accent, anuvṛtti, exceptions, ambiguity, composition and global precedence may remain unresolved. Events belonging to the same optional rule must not be interpreted as separate autonomous derivations.
- The frozen research ledger is reused; no new source extraction or manuscript authentication.
- The 500 previously reference-only IDs retain their original independent reference witnesses. No witness values are replayed as implementations.

## API
```python
from sanskrit_engine import GrammarContext, propose_native_031
c = GrammarContext("अग्नी", number="dual", evidence="dual ending")
assert propose_native_031(c, rule_id="1.1.11")[0].value == "pragṛhya"
```

The result is a tuple of local Event objects, not a surface inflection or a global rule-scheduling decision. The optional rule_id restricts the query, not the conditions. Unknown or unproven tag facts do not satisfy the corresponding guard.

## Checks
`python -m unittest discover -s tests -v`

Per-rule tests construct typed positive contexts to exercise the declared guard, compare the concrete operation type and values, reject missing context, and remove each explicit tag to check rejection. Hand-authored examples exercise selected phoneme, designation, affix and voice operations. This is contract testing, not independent linguistic validation of all 500 rules; optional backends remain skipped locally. Coverage tests now assert the new native/reference overlap without modifying the stored witnesses.

See `sanskrit_engine/data/native_031.tsv` for rule-by-rule guard, action, saved conditions, operation and source comparison. The 480 frozen textual comparison flags are not closed by this implementation work.
