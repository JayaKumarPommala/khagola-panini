# Run 10 — automatic prakriyā construction (0.40.0)

Base: 0.39.0, all 3,983 catalogue IDs with bounded execution roles.
Branch: feature/sanskrit-engine. No change to the frozen catalogue.

## Implementation

The new public entry point is `derive_prakriya(request)`. No caller constructs
a rule ID list, supplies an expected output, or chooses a local rule winner.

- **NominalRequest:** caller declares lexical class, case and number. The
  scheduler constructs suP selection, marker identification and deletion,
  affix substitutions, augments, dependent vowel operations, junction,
  pada designation and final Tripādī operations. Regular masculine a,
  neuter a and feminine āp are supported within the prior lexical bounds.
- **ParticipantRequest:** typed, evidence-backed semantic judgments feed the
  existing kāraka designation, expression status and case selection operators
  before the nominal workflow. Unresolved alternatives produce an ambiguous
  result; an explicitly selected licensed alternative may proceed. Special
  constructions require separate contextual evidence. The engine does not
  infer a participant's semantic role from spelling.
- **VerbRequest:** root, person, number, tense and pada select the class-1
  present active path: tiṅ, śap, teaching markers, root grade, thematic
  junction, jh substitution, lengthening, pada designation and final s.
  Seven prior roots remain the lexical whitelist.
- **JunctionRequest:** explicit saṃhitā and boundary type control discovery
  of applicable vowel or stop rules. The native vowel precedence resolver
  chooses among actual proposals. Stop processing retains the virtual
  boundary throughout the compiled multi-pass VM.
- The scheduler uses existing stateful adapters and the coordinator for
  context-dependent detection and execution, not the legacy surface
  inflect/conjugate APIs. The phase schedules are bounded, explicit and
  inspectable; they are not a general solver that discovers every possible
  Aṣṭādhyāyī stage from the catalogue.
- `Derivation` reports status, output, generated phase schedule, actual
  applied steps, candidate identities, evidence, and final historical read
  records. No guessed surface is returned when the request is unsupported.

## Historical state

`RuleHistory` retains stable token IDs and variable-width anchored edits.
Reader projections use 6.4.22 and 8.2.1, with the bounded 8.2.2 and 8.2.3
exceptions already recorded by the metarule modules. Disjoint visible
rewrites are rebased onto the actual surface atomically; hidden dependencies
and overlaps are rejected rather than overwritten. Tripādī writes are
ordered. `execute_reader` builds an actual registered rule context from
the reader-visible state, checks operand ownership, inspects the rule, and
commits a mandatory single-base phoneme rewrite. Final s-to-ru-to-visarga,
affixal ṣatva, ṇatva and stop-junction history are wired into the automatic
path. Retain and nonmatch reads do not fabricate writes.

Limit: pre-Tripādī lexical and affix stages use the existing typed
coordinator state and trace, not a unified token-identity history across
all channels. The new reader supports one contiguous unaccented phoneme
edit, not arbitrary disjoint multi-channel or accent rewrites. Optional
historical edits needing a choice and hidden-anchor dependencies are
deliberately rejected. Full 6.4.22/8.2.1 rule interactions remain unaudited.

## Correctness repairs

- Instructional ṅasi's final i is nasalized in the existing teaching form;
  strip markers for the feminine āp augment context.
- Vocative singular uses the correct first-case inventory and elision;
  distinguish tiṄ designation from the literal affix name.
- Realize jhi as ant + i in the regular thematic verbal path, correcting
  the previous erroneous generic antai expectation for this specific slot.
- Preserve the stop-junction delimiter across the actual native passes,
  including dental-to-palatal intermediate forms.

## Validation

See [validation matrix](PRAKRIYA_040_VALIDATION.tsv). The automatic API
is tested against 78 independently transcribed NSU paradigm cells (77
exact spellings plus one explicitly checked accusative citation spelling
difference), alongside 1,145 legacy differential requests (967 forms and
178 intentional unsupported boundaries). These are overlapping matrices,
not counts of unique words or uniquely validated sūtras. Semantic tests
cover ordinary and special case selection, expressed roles, explicit
motion alternatives, ambiguous designation, and unlicensed alternatives.
Historical tests cover disjoint rebasing, atomic overlap rejection,
Tripādī ordering, bounded visibility exceptions, and actual reader dispatch.

Full regression: 274 tests discovered, 263 passed, 11 optional-backend
skips, zero failures. The automatic suite adds 13 test methods.

## Ledger boundary

The 3,983 integration roles remain 3,881 state stages, 53 scope owners,
and 49 instruction operators; no query-only IDs. That coverage remains
distinct from automatic execution coverage. The new automatic path does
not establish comprehensive rule selection for derivation of compounds,
kṛt/taddhita, other nominal classes, irregular roots, other lakāras/padas,
accent, Vedic grammar, arbitrary optional branches or full sentence
syntax. Nor does it establish new independent Sanskrit source
authentication of every sūtra. Those remain explicit open work; do not
infer full autonomous Aṣṭādhyāyī coverage from the integration total.
