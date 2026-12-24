# Declarative grammar compiler

`grammar_vm.py` compiles `sanskrit_engine/data/rules_core.json` into the
existing scheduler. Run `python3 -m sanskrit_engine.grammar_vm` to validate
and list the bundled rules. Source IDs are checked against the pinned,
checksum-verified catalogue. An ID check establishes identity only.

## Definition format

- `classes` maps names to token lists. A pattern item beginning with `@`
  matches a class. Other items match literal tokens.
- `pattern` is a nonempty sequence. `focus` is a half-open slice of the
  match to replace. Its default is the entire match. Equal endpoints
  designate insertion.
- `emit` is a list of literals or objects with a zero-based `ref` and an
  optional `transform`. Transform values may be tokens or token lists.
  An empty list deletes the focus.
- `when` requires exact, typed context values. A known mismatch blocks
  the rule. A missing required value on an otherwise matching rule raises
  `MissingContext`.
- `relations` currently supports `same_class` by comparing two matched
  tokens through a named transform mapping of family identifiers.
- `scope` uses an explicitly curated inheritance registry. `optional`
  requires a scheduler choice. `grounds` records explicit precedence
  with a source and explanation. Unresolved overlaps raise an error.

## Execution boundaries

The bundled definitions cover five bounded vowel junction rules,
it-marker deletion after markers have been identified, two vowel designations, and the three supported stop rules (8.2.39, 8.4.40 and 8.4.55). The affix, designation and supported stop-sandhi paths use the same compiler
as the vowel adapter. Stop rules run in explicitly declared stages. Stage
order is authored in the JSON document and is not inferred from rule numbers.
When a caller supplies a domain, definitions for other domains are skipped.

The compiler does not infer grammatical interpretations, lexical
eligibility, marker identification, full anuvṛtti, or general Tripādī
visibility from the sūtra text. A new definition needs source review,
context and exception fixtures, precedence evidence where applicable,
and integration tests. Test fixtures using arbitrary token rewrites
exercise compiler mechanics and do not assert Sanskrit rules.

The reference vowel implementation remains available through `join`.
The grid comparison checks 432 vowel/context combinations against it.
This checks implementation agreement and does not independently establish
historical or textual correctness. The local benchmark is documented in the
implementation ledger. The general compiler currently adds runtime overhead
compared with the specialized reference vowel path.
