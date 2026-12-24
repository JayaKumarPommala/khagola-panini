# It markers and vowel strengthening

## Instruction forms

`it_rules.Upadesa` carries phonemes, the grammatical kind, the suffix
class and explicitly marked nasalized vowel positions. `identify` returns
markers and decisions, including exclusions. `delete_markers` removes
the designated sounds while the caller can retain the identification.

The implementation covers these conditions in the typed input model.

| Sūtra | Supported action |
|---|---|
| 1.3.2 | Mark explicitly identified nasalized vowels. |
| 1.3.3 | Mark a final consonant. |
| 1.3.4 | Retain final tusma sounds in a vibhakti. |
| 1.3.5 | Mark initial ñi, ṭu and ḍu in a dhātu. |
| 1.3.6 | Mark initial ṣ in a suffix. |
| 1.3.7 | Mark initial cuṭū sounds in a suffix, subject to supplied exceptions. |
| 1.3.8 | Mark initial laśaku in a suffix outside taddhita. |
| 1.3.9 | Delete designated sounds through the shared compiler. |

The caller supplies instruction status and nasalization. Surface spelling
alone cannot establish either. Exceptional retention is explicit. The
closed tiṅ inventory retains jh in jhi and jha for 7.1.3. Commentaries
can differ on whether jh receives it designation before substitution.
The engine preserves the existing derivation convention.

The bundled inventory contains the suP and tiṅ instruction forms. This
does not imply that all conjugation classes or voices are executable.

## Grade decisions

`designations.grade_before` requires an independently licensed grade
rule and a typed suffix. It checks 1.1.5 for k, g or ṅ markers. The
inclusion of g follows a traditional interpretation of kṅiti. Other
interpretations exist. It also supports 1.1.4 when root deletion before
an ārdhadhātuka suffix is established, and 1.1.6 for dīdhī, vevī and the
iṭ augment. The caller supplies those contexts.

The present-active path uses this check before its existing 7.3.84
operation. General licensing of grade rules, all exceptions and
ārdhadhātuka classification remain open.

## Sources

The pinned sūtra transcription is recorded in the catalogue. Consult
the Kāśikāvṛtti and the source notes for interpretation.

- [1.3.5 with commentary](https://www.bodharesearch.in/library/sections/ashtadhyayi/1.3.5)
- [1.3.7 with Kāśikā](https://vedicreader.com/v/s/1.3.7)
- [1.3.8 with Kāśikā](https://vedicreader.com/v/s/1.3.8)
- [1.1.5 and commentary](https://www.bodharesearch.in/library/sections/ashtadhyayi/1.1.5)
- [1.1.6 commentary](https://sanskritdictionary.com/panini/1-1-6)
