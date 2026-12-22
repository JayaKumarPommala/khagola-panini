# Coverage and validation

The engine is a bounded prototype. It does not execute every sūtra.

| Area | Status |
|---|---|
| Vowel junctions | Partial, five cited rules with explicit boundaries |
| Sound-list notation | Payload expansion, no automatic savarṇa extension |
| Nominal morphology | Compiled surface paradigms, restricted stems |
| Verbal morphology | Four roots, present active surface forms |
| Conflict handling | Generic explicit partial-order policy, local sandhi override |
| Anuvṛtti and scope | Not implemented |
| Rule-relative asiddha | Callback interface only, Sanskrit policy not implemented |
| General derivation of inflection | Not implemented |
| Vedic accent, semantic conditions | Not implemented |

Tests cover 121 vowel pairs in the original 11-vowel test grid, additional
internal ec examples, script conversion, paradigms, policy conflicts,
optional choices, visibility hooks and termination. A passing test suite
checks these fixtures and software behavior. It does not establish complete
textual authentication or correctness for arbitrary Sanskrit.

The research checkpoint E3-3847 reports 3,983 registered sūtras, 3,847 at E3,
136 at E1, and zero complete audits. Its synthetic comparisons report 89
agreements and 21 differences out of 110. These are research statuses and
are not engine coverage numbers.

To expand coverage, authenticate each rule's scope and inherited terms,
construct positive and negative derivations with source locators, validate
conflicts against commentary and add regression tests before enabling it.
