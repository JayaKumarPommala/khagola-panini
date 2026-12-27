# Run 11 — expanded automatic grammar and multi-channel state (0.41.0)

Base: 0.40.0 on feature/sanskrit-engine. Frozen catalogue and 3,983
bounded execution roles retained. This checkpoint expands native automatic
formation, not the count of local rule mappings.

## New native request paths

`derive_prakriya` accepts the existing v0.40 requests plus:

- **CompoundRequest**: typed semantic relation, member identities, kind,
  case and explicit qualification that special substitutions, ordering and
  prohibitions have been adjudicated. The scanner tests registered row-based
  compound-classification candidates in 2.1–2.2. Regular two-member genitive
  tatpuruṣa, karmadhāraya, bahuvrīhi and mutually conjunctive dvandva
  stems; two licensed a-final avyayībhāva paths (2.1.7 and 2.1.15)
  with 2.4.83 am. The input members are already nominal stems; do not
  invent intermediate case affixes or deletion events. Unknown exceptions,
  reversed member order, compound-specific replacements, arbitrary nested
  compounds, dvigu realization, and samāsānta are not generalized.
- **KrtRequest**: the selected licensed suffix and root are converted from
  instructional forms using the real marker engine. Supports bhū/kṛ + ktvā,
  bhū + ktavatu, kṛ + tṛc/tavya, and paṭh + anīyar. Native guṇa is applied
  only in the qualified contexts. No generic claim for the full kṛt inventory.
- **TaddhitaRequest**: regular abstract-property tva/tal (5.1.119; tal
  followed by ṭāp), and two descendant stems nara/dakṣa + iñ (4.1.95,
  6.4.148, 7.2.117). Alternatives remain explicit. Other meanings and
  stronger lexical exceptions remain unimplemented by this automatic path.
- **LakaraRequest**: ten traditional technical lakāras, with optative and
  benedictive liṅ separately licensed (eleven semantic choices).
  The new native thematic suffix patterns support laṭ, laṅ, loṭ, vidhiliṅ
  for the prior regular root set and the five qualified 7.3.78 roots
  pā (drinking sense explicitly declared), ghrā, sthā, dṛś, sad.
  Synthetic lṛṭ/lṛṅ supported for bhū, paṭh, vad; luṭ third singular for
  those roots. Isolated bhū third-singular liṭ, luṅ, āśīrliṅ patterns;
  juṣ Vedic leṭ third singular follows the pinned X0003 joṣiṣat branch
  and its optional augment/ending choice. All ten have at least one
  tested realization, not all root/person/number/pada combinations.
  Some ending and affix transformations are explicitly bounded morphological
  patterns tagged with the controlling rule, not a complete execution
  of every intervening sūtra. No claim of complete optional alternatives.
- **AccentRequest**: explicit lexical vowel tone sequence; bounded
  8.4.66–67 dependent svarita with documented school alternatives.
  Text rendering remains unaccented with a separate tone vector; does
  not infer lexical udatta, recensional variants or full Vedic accent.
  Actual compound-accent adapters are exercised over both member channels.

The prior v0.40 paths remain supported via the same API. Missing contexts,
unsupported lexical classes, and unresolved alternatives return no surface.

## Catalogue-wide discovery

`discover_rules(state, provider, ...)` visits all 3,983 registered IDs
without a caller-supplied numeric rule range. It distinguishes positive
events, explicit nonmatches, missing contexts and rejected contexts.
Scope and instruction owners remain marked as such and never masquerade
as surface rules. Optional historical views and explicit native scope
plans are accepted. The provider must supply complete typed grammatical
facts for each assessed rule, not just a surface spelling.

`select_candidate` requires an assessed candidate set and an explicitly
qualified precedence relation. Incomplete global discovery is not silently
treated as a negative result; a bounded consumer may opt into selection
among assessed candidates. It will not automatically resolve optional,
multiple-event or blocking proposals or invent precedence by numerical
order. This is general discovery infrastructure, not autonomous complete
context acquisition or an unrestricted terminating derivation solver.

## Multi-channel historical visibility

`StateHistory` covers all fields of the immutable coordinator State:
base (including tones, moras, spans, phoneme relations), right member
(including tones), affix slot, and grammar (syntax, facts, instructions,
pada). It constructs reader-relative projections using the existing
6.4.22 / 8.2.1 and bounded 8.2.2–3 visibility policy. A transaction stores
before/after owner images and read dependencies; all changes are replayed
and checked before append. Disjoint owners can be rebased; overlapping
writes, hidden dependencies, stale coordinates/grammar and reversed Tripādī
ordering reject atomically. Actual registered reader dispatch validates
state ownership and conservatively reads all channels. Contiguous new
native rewrite stages share this history; explicit realization patterns
still appear in the ordinary derivation trace. Accent sequence edits use
the same owner transaction.

This is conservative channel-level concurrency and visibility. It is
not arbitrary token-level rebasing within every owner or a single history
covering all old and new morphological phases; v0.40 token identity
history remains available for supported single-base edits. Full
annotation remapping across arbitrary phoneme changes and general
multi-channel optional-branch execution are still open.

## Validation and provenance

See [validation matrix](PRAKRIYA_041_VALIDATION.tsv). 80 form checks,
3 accent checks, 11 licenses, 12 negative tests, 6 additional comparisons
to existing pinned external result snapshots (overlapping the 80 form
checks), catalogue accounting, and transaction tests. Full suite:
289 test methods, 278 passed, 11 optional-backend skips, no failures.

The six pinned external output checks use the repository's prior
reference witness register for 2.1.7, 2.1.15, 3.2.135, 3.4.7, 4.1.95
and 5.1.119. The external Vidyut dependency/replay binary is not installed
in this environment; no new live reference replay or manuscript
authentication is claimed. Other new forms are explicit expected
regression fixtures, not independent source authentication. The 78
existing NSU cells and 1,223 v0.40 matrix cases remain in the regression.

## Remaining coverage boundary

All 3,983 IDs retain the prior bounded roles (3,881 state-stage, 53 scope,
49 instruction). The new native automatic coverage is wider, but complete
compounds/Kṛt/Taddhita, all irregular root classes, every lakāra combination,
full Vedic accent, autonomous fact inference, optional-path search,
all metarule conflict adjudication, and unified historical visibility
over all derivational stages are not established. Do not use the
catalogue count, scanner visit count, or representative lakāra coverage
as evidence of full linguistic completeness.
