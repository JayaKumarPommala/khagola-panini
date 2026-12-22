# Textual sources and interpretation

- Pāṇini, Aṣṭādhyāyī, 6.1.77 (इको यणचि), 6.1.87 (आद्गुणः),
  6.1.88 (वृद्धिरेचि), 6.1.101 (अकः सवर्णे दीर्घः).
- 1.1.51 (उरण् रपरः) supports the r-bearing substitution in the
  implemented ṛ/ṝ guṇa examples.
- 4.1.2 lists the nominal endings. The nominal module gives selected
  surface forms and does not claim a stepwise derivation from that sūtra.
- [GRETIL Sanskrit text](https://www.gretil.uni-goettingen.de/gretil/corpustei/transformations/html/sa_pANini-aSTAdhyAyI.htm)
- [Patañjali, Mahābhāṣya](https://gretil.sub.uni-goettingen.de/gretil/1_sanskr/6_sastra/1_gram/pmbhassu.htm)

The local research checkpoint panini-E3-3844-delta.zip records the relevant
sūtras with preliminary interpretations and explicitly pending full audits.
The implementation selects only a bounded classical vowel domain. Examples
and test tables are modern test fixtures. They establish software behavior
within the stated scope, and require further independent textual review
before claiming general grammatical correctness.

## Extended prototype

- 6.1.78 is enabled only for an explicitly internal junction.
- 1.1.71 motivates the Māheśvara-list expansion. Marker occurrences are
  explicit and the returned payload is not a full designation operation.
- 1.1.1–3 and 1.1.51 motivate the limited vowel designation and grade helpers.
  Grade application requires a separately licensed operation.
- 3.1.68 and 3.4.78 are reference points for the compiled present active
  paradigms. The implementation does not replay their affix derivations.
- The E3-3847 research checkpoint remains preliminary, with complete audits
  outstanding. The generic conflict policy makes no claim to implement
  1.4.2 or 8.2.1 universally.
