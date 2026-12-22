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

## Present-active derivation

The closed affix inventory uses 3.4.78 and 3.1.68. Markers are
identified and removed in separate steps under 1.3.3, 1.3.8 and
1.3.9. Final dental/s/m of vibhakti is retained under 1.3.4.
The jh of jhi is retained for substitution under 7.1.3.
See [Kāśikā and discussion of 7.1.3](https://sanskritvidya.com/panini/7/1/3)
and [the 7.3.101 derivation](https://ashtadhyayi.com/sutraani/1.4/13).
The displayed traces use a simplified sequence for the supported domain.

## Nominal derivation

The bounded suP path uses 4.1.2, 1.3.2–4, 1.3.7–9, 2.3.47/49,
1.4.14, 6.1.69/78/87/88/101/102/103/107, 6.4.3, 7.1.9/12/13/54,
7.3.102/103/104, 8.2.66, 8.3.15/59.
Affix substitutions retain technical identity until their conditions are
resolved. Final visarga assumes pause. See the
[Siddhāntakaumudī discussion](https://sa.wikisource.org/wiki/सिद्धान्तकौमुदी/प्रकरण‌०१-१०)
and [a traditional paradigm](https://arshavidyacenter.org/new/sanskrit/shabdamanjari.pdf).
The traces are simplified for the supported regular class and require
further independent textual audit.

## Bounded scope inheritance

6.1.72 supplies saṃhitā context and 6.1.77 supplies the following-vowel
condition used with 6.1.78. See the [Kāśikā and related explanations for
6.1.78](https://www.ashtadhyayi.com/sutraani/6.1.78) and the
[6.1.72 text](https://sanskritdictionary.com/panini/6-1-72).
The scope graph records selected dependencies only. It does not infer the
complete adhikāra range or all inherited terms. The internal-boundary
restriction on the implemented 6.1.78 path is a prototype restriction.

## Bounded Tripādī visibility

8.2.1 (pūrvatra asiddham) motivates the rule-relative view of
Tripādī substitutions. See the [sūtra](https://ashtadhyayi.github.io/suutra/8.2/8.2.1/)
and the [8.2.66 explanation with 8.3.15 examples](https://sanskritvidya.com/panini/8/2/66).
The implemented pause path assumes a caller-established pada-final s.
The ru marker and its deletion are recorded in the derivation trace;
the visibility history stores the normalized r substitution.
The model uses fixed-width slots and strictly earlier rule numbers.
It does not implement all asiddha exceptions, length-changing operations,
or a general interpretation of 8.2.1.

## Scoped precedence

1.4.2 (vipratiṣedhe paraṃ kāryam) is applied only after an equal-strength
conflict has been explicitly established. The
[Kāśikā discussion](https://sanskritdocuments.org/~sanskrit/learning_tools/ashtadhyayi/vyakhya/1/1.4.2.htm)
distinguishes such conflicts from general/exception relations.
The [6.1.77 explanation](https://sanskritvidya.com/panini/6/1/77)
identifies 6.1.101 as blocking yaṇ in the homogeneous-vowel domain.
The equal-strength test is synthetic and does not establish a classical
conflict. General identification of equal strength remains unimplemented.

## Bhū present-active validation

The [Siddhāntakaumudī, tiṅantabhvādiprakaraṇam](https://www.premabase.com/siddhanta-kaumudi/p44/textbook/index.html)
learner edition presents SK 2166–2169, the guṇa and ec substitutions,
and the complete bhū laṭ parasmaipada paradigm following the discussion
of thematic lengthening. The Sanskrit rule text and English explanations
were consulted in that edition. The nine forms are recorded in
`tests/test_bhu_classical.py`. This is a comparison against a published
presentation, with manuscript and commentary collation still outstanding.

For bhū, 3.4.113 establishes sārvadhātuka status, 7.3.84 gives o
as guṇa of ū, and 6.1.78 replaces o with av before the thematic a.
The current path is specific to bhū and does not infer guṇa for all roots.

## Rāma nominal validation

The Sanskrit [Laghusiddhāntakaumudī, ajantapuṃliṅgaprakaraṇam](https://sa.wikisource.org/wiki/अजन्तपुंलिङ्गप्रकरणम्)
lists rāmān under 8.4.37, rāmeṇa under 7.1.12, rāmāṇām
under 6.4.3 and rāmeṣu under 8.3.59. The
[Siddhāntakaumudī section](https://sa.wikisource.org/wiki/सिद्धान्तकौमुदी/प्रकरण‌०१-१०)
also gives examples including rāmābhyām, rāmebhyaḥ and rāmayoḥ.
The 24-form test includes regular forms reconstructed from the paradigm;
it does not claim every cell is independently quoted from these pages.
The ṇatva implementation is restricted to rāma instrumental singular and
genitive plural. Other environments and manuscript variants await review.

## Same-pada ṇatva

The [8.4.1](https://sanskritvidya.com/panini/8/4/1),
[8.4.2](https://sanskritvidya.com/panini/8/4/2) and
[8.4.37](https://sanskritvidya.com/panini/8/4/37) explanations
supply the r/ṣ trigger, permitted interveners and pada-final restriction.
The scanner requires an explicit same-pada assertion and tagged num
positions. It does not infer morphological augments or cover other
ṇatva rules and exceptions. The 8.4.37 explanation contrasts final
rāmān with medial ṇatva. Tests include synthetic blocker cases.

## Nī present-active derivation

The [Kāśikā on 7.3.84](https://sanskritvidya.com/panini/7/3/84)
includes nī's nayati among its examples. The published
[prakriyā](https://www.learnsanskrit.org/vyakarana/tinanta/prakriya/)
shows nī → ne → nay before the thematic vowel, including the
singular, dual, plural and first-person steps. The
[Sanskrit teaching text](https://sanskrit.nic.in/msp/upload/digitized_slm_pdf/Prak_Shastri/1st_year/PS_I_01_P2_Path_1_6.pdf#page=40)
lists the first three forms. Remaining paradigm cells are generated
expectations, pending independent textual collation. The caller selects
parasmaipada; the engine does not determine pada eligibility.

## Ji present-active validation

National Sanskrit University, Tirupati, Śabdadhāturūpāṇi,
[ji section](https://nsktu.ac.in/storage/2022/11/CDOE-Study-PRAK-Sastri-Paper.3-Tarkasangraha-Shabdarupam-Dhaturupam.pdf#page=153)
classifies ji as bhvādi parasmaipada and gives all nine laṭ forms.
The test compares each form in Devanāgarī. The derivation licenses
7.3.84 (i → e) and 6.1.78 (e → ay) for this root.
The published table checks surface forms, with independent review of
every intermediate step and manuscript variants still pending.
