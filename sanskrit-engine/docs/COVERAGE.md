# Coverage and validation

Historical bounded-engine snapshot. For current coverage see [implementation ledger](IMPLEMENTATION_LEDGER.md) and [per-sūtra ledger](RULE_COVERAGE.tsv).

The engine is a bounded prototype. It does not execute every sūtra.

| Area | Status |
|---|---|
| Vowel junctions | Partial, five cited rules with explicit boundaries |
| Sound-list notation | Payload expansion, no automatic savarṇa extension |
| Nominal morphology | Traced suP derivations, seven extended stems; first two cases and address on caller-declared regular a-stems |
| Verbal morphology | Seven roots, present active affix derivations with traced operations, including bhū, nī and ji guṇa and ec substitution |
| Conflict handling | Scoped evidence-bearing precedence, local sandhi exception and explicitly declared equal-strength pairs; general interpretation pending |
| Anuvṛtti and scope | Partial explicit inheritance for 6.1.72/77/78; general scope inference pending |
| Rule-relative asiddha | Partial fixed-width Tripādī history; general policy and exceptions pending |
| General derivation of inflection | Partial suP and tiṅ paths only |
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

## Affix derivation limits

The verb path is restricted to class-1 parasmaipada laṭ for seven roots. The bhū paradigm is checked against the Siddhāntakaumudī learner edition.
It traces 3.4.78, 3.1.68, it designation and 1.3.9, with selected
7.1.3, 6.1.97, 7.3.101, 8.2.66 and 8.3.15 operations.
The jh of jhi is retained for 7.1.3 in this domain. The model assumes
a completed pada at pause for final visarga. General exceptions,
ātmanepada, other lakāras and other verb classes remain unimplemented.

## Nominal derivation limits

All cases and address forms are traced for deva, gaja, loka, bāla, aśva,
megha and rāma. Other caller-declared regular masculine a-stems are supported
for nominative, accusative and address. The whitelist avoids unimplemented
general stem-conditioned retroflexion. The bounded same-pada scanner handles 8.4.1–2 and 8.4.37. The engine does not infer gender or class.
