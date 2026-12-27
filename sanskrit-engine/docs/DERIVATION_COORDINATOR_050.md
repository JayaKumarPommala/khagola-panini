# Run 20 · Supplemental readings, Leṭ and accent

27 December 2026 · 0.50.0 · `feature/sanskrit-engine`

## What the sources support

The [register](SUPPLEMENT_050.tsv) accounts for every open ID from Run 19.
Counts measure inventory positions. A pair of spellings may share one
source token, and a Vedic perfect need not settle the present Gaṇa.

| Disposition | IDs | What runs |
|---|---:|---|
| Ten classical categories | 24 | Nine kartari cells per licensed voice and category |
| Partial | 2 | Laṭ, Loṭ, Laṅ and VidhiLiṅ for kṣviḍ and chṛd |
| Ṛgvedic | 22 | 90 additional morphological readings over 67 DCS tokens |
| Isolated | 4 | Cited junction only |
| Alternative only | 30 | Explicit target, with its own identity and history |
| No selected reading | 51 | The register retains the outstanding question |

Of the original 133, 81 still lack native output under the requested ID.
Six earlier exclusions are outside this queue. The 30 alternative analyses
produced 2,700 native cells in the tested voice. They do not increment
the requested-ID totals. For instance, 01.2287 and 09.0044 share bandh.
Vācaspatyam 35264 gives the kryādi badhnāti. Only an explicit choice of
09.0044 produces that analysis.

### Source decisions and limitations

* [Lexical readings](../sanskrit_engine/data/sources_050.tsv) distinguish
  Sanskrit spellings, preverbs and the canonical paradigms used to model
  uncited cells. The Kāśikā references for preverbs document ordering
  and sandhi. They do not attest every generated compound verb. VCP 13628
  has saṃvavāhatuḥ, while the modeled perfect uses the DP vah paradigm.
* WDP 23.9 gives the sound sense of kṣviḍ. The active optative in Manu
  4.64 is written with external sandhi before na. VCP 16231 has a different
  middle sense. The four active present-system rows use the former analysis.
* In 10.2108, VCP 19989 gives cīvayati. The selected cīv spelling now
  persists through the nonpresent forms. The model keeps -ay- before iṭ
  and removes it in the active benedictive.
* Gopatha Brāhmaṇa 2.6.14vv has chandate. RV 10.27.8 has the distinct
  derived chandayāte. The Cad and Cand entries share these witnesses.
  Bhāgavata 6.9.22 has ati-titarti. The selected Leṭ readings for 03.2012
  are DCS perfect subjunctives under tur. These readings leave the rest
  of the paradigms unlicensed.
* RV 10.86.7 uve is marked as an adverb in DCS. RV 1.174.2 danaḥ is
  marked as an injunctive of dan. Neither establishes the requested
  finite reading. Nirukta 9.11 mentions sthirater in an etymology.
  Ṛtusaṃhāra 1.21 in the checked edition reads avekṣamāṇam.
* [Ṛgvedic additions](../sanskrit_engine/data/rigveda_050.tsv) require
  the DCS lexical identity, mood, person and number plus matching
  padapāṭha signs. Some MW analyses differ from DCS. The register
  identifies shared stems, spelling variants and disputed analyses.
  RV 8.26.10 preserves intervocalic ḻ. A final visarga precedes its
  accent mark in rendered Devanagari.

## Accent results

[The fixed comparison](ACCENT_050.json) retains Run 19's 9,321 scored
readings and 24 [unaligned cases](ACCENT_050_UNALIGNED.tsv). The
[transition file](ACCENT_050_CHANGES.tsv) tracks all 411 original errors.
Unaided predictions went from 8,910 to 8,974 exact. All 8,910 previously
correct cases stayed correct. Of [347 remaining errors](ACCENT_050_ERRORS.tsv),
339 concern retention or suppression and eight concern the high vowel.
Leṭ improved from 594 to 602 exact out of 639. This is an in-sample
comparison with the morphology fixed. It is not a held-out accuracy estimate.

The rules handle repeated relatives, lengthened yenā, coordination,
nominal agents in -tā, adjacent finite compounds and lexical placement.
Several rules select among possible clause analyses heuristically.
The predictor receives no verse number or stored accent.

The optional [concordance](CONCORDANCE_050.json) instead uses the typed
request and exact unaccented context. Its index pairs DCS token IDs
with 128-bit fingerprints of three segmented spans, preserving their
boundaries. Supply the preceding pāda within the stanza, then the words
before and after the finite verb. At the beginning of a stanza the first
span is empty. Matching returns all agreeing native histories and
abstains on conflicting or absent witnesses. RV 1.39.6 and 8.7.28 have
the same praṣTiḥ … rohitaḥ context with different tones on vahati.
The preceding pāda distinguishes them.

Retrieval reproduces all 411 prior disagreements and all 9,321 scored
readings. On the expanded index it matches 9,421 of 9,446 readings
across 9,372 distinct DCS tokens. The remaining 25 readings have no
reliable contextual alignment. These are retrieval results on indexed
material, separate from the unaided error count.

## Native validation

The [default matrix](GANA_050_AUDIT.json) tested 1,899,612 requests.
It completed 443,924 (2,611 more than Run 19) and returned unsupported
for 1,455,688. The [per-root table](GANA_050_ROOT_COVERAGE.tsv) covers
3,198 inventory positions across ten Gaṇas. Including explicit Vedic
selection, 3,111 have some output. Of these, 2,608 have a full nine-cell
kartari row in every classical category. This allows different licensed
voices across categories. Coverage does not imply both voices or all prayogas.

The comparator found no mismatches in the checked rows. It directly
matched 400,354 outputs and matched 27,783 through DP alignment.
Another 900 preverb forms were compared after applying the same
junction function to the reference verb. This checks composition,
not independent Sanskrit attestation. The JSON also lists separately
modeled dictionary rows, citations and reviewed exceptions.

The source checkout and an isolated installed wheel produced identical
matrix, accent, retrieval and Leṭ reports. Both ran 362 tests with
351 passes and 11 optional external-reference skips. Native generation
does not call the external comparator.

[Leṭ grid](LET_050.json) · The three systems and two voices cover
172,692 requested cells. Models returned 126,048 variants in 78,912
cells across 2,744 IDs. All 689 indexed Leṭ readings were reproduced
segmentally. The other 93,780 cells have no modeled result.

A request without an explicit system can now explore the present, aorist
and perfect branches. A supplied principal part still requires a named
system and evidence. Joined prefix modeling uses supported SLP1
junctions and counts vowel nuclei after sandhi. It does not provide
unrestricted prefix sandhi, sanādi, prayoga or Vedic accent inference.
The verse API still requires a licensed witness. An empty cell can mean
missing evidence or an inapplicable combination.

## Sources and reproduction

* [Run 16 Sanskrit files](DERIVATION_COORDINATOR_046.md) supply the
  Dhātupāṭha and Kāśikā. Use the pinned Westergaard XML and the two
  full Cologne dictionaries linked in [Run 19](DERIVATION_COORDINATOR_049.md).
  The checker accepts extracts preserving the complete referenced L entries.
* [GRETIL Sanskrit text](https://github.com/ambuda-org/gretil/tree/96e96220c686c9083d1646f85d5289cf0ab9e9ff/1_sanskr/tei)
  supplies the Gopatha Brāhmaṇa, Bhāgavatapurāṇa, Manusmṛti and
  Yāska's Nirukta. Use their sa_*.xml files in TEI. The checks search
  the relevant passages literally and also accept line-preserving extracts.
* [Run 17](DERIVATION_COORDINATOR_047.md) supplies the two padapāṭhas.
  The morphology and context inputs are the same unaccented DCS extracts
  as Run 19. Use [Run 15](DERIVATION_COORDINATOR_045.md) for REFS.

```sh
export PYTHONPATH=.
python tools/build_rigveda_050.py verbs.csv pada.tsv swara.xml sanskrit_engine/data/rigveda_050.tsv
python tools/audit_accent_050.py --build padas.tsv verbs.csv annotations.tsv sanskrit_engine/data/contexts_050.tsv
python tools/check_sources_050.py DIR wdp-mw.xml vcp.txt skd.txt TEI docs/SUPPLEMENT_050.tsv
python tools/audit_accent_050.py padas.tsv verbs.csv annotations.tsv docs/ACCENT_049_ERRORS.tsv docs
python tools/check_concordance_050.py padas.tsv verbs.csv annotations.tsv docs/CONCORDANCE_050.json
python tools/check_let_049.py docs/LET_050.json
python tools/audit_gana_050.py --out docs --reference REFS
python -m unittest discover -s tests
```
