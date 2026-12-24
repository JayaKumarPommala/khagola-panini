"""Identify it markers in explicitly typed grammatical instruction forms.

Nasalization and exceptional retention must be supplied by the source.
Ordinary surface words cannot establish upadeśa status.
"""
from dataclasses import dataclass
from .phonology import ALL, CONSONANTS, VOWELS

CU_TU = frozenset(("c","ch","j","jh","ñ","ṭ","ṭh","ḍ","ḍh","ṇ"))
LA_SHA_KU = frozenset(("l","ś","k","kh","g","gh","ṅ"))
TU_SM = frozenset(("t","th","d","dh","n","s","m"))
ROOT_PREFIXES = (("ñ","i"), ("ṭ","u"), ("ḍ","u"))


@dataclass(frozen=True)
class Marker:
    index: int
    sound: str
    rule: str


@dataclass(frozen=True)
class Upadesa:
    sounds: tuple[str, ...]
    kind: str  # dhatu, pratyaya or agama
    suffix_class: str = "other"  # other, vibhakti or taddhita
    nasalized: tuple[int, ...] = ()
    retain_initial: str | None = None  # source or interpretation of exception

    def __post_init__(self):
        if not isinstance(self.sounds, tuple) or not self.sounds or any(s not in ALL for s in self.sounds):
            raise ValueError("nonempty phoneme sequence required")
        if self.kind not in ("dhatu","pratyaya","agama"):
            raise ValueError("unknown instruction kind")
        if self.suffix_class not in ("other","vibhakti","taddhita"):
            raise ValueError("unknown suffix class")
        if self.kind != "pratyaya" and self.suffix_class != "other":
            raise ValueError("suffix class requires a pratyaya")
        if len(set(self.nasalized)) != len(self.nasalized) or any(
                type(i) is not int or not 0 <= i < len(self.sounds)
                or self.sounds[i] not in VOWELS for i in self.nasalized):
            raise ValueError("nasalization must identify distinct vowel positions")
        if self.retain_initial is not None and not self.retain_initial.strip():
            raise ValueError("initial retention requires an explanation")


@dataclass(frozen=True)
class Decision:
    rule: str
    index: int
    marked: bool
    reason: str


@dataclass(frozen=True)
class Identification:
    markers: tuple[Marker, ...]
    decisions: tuple[Decision, ...]


def identify(form: Upadesa) -> Identification:
    """Apply the supported 1.3.2–1.3.8 designation conditions."""
    sounds = form.sounds
    markers, decisions = [], []

    def decide(rule, index, marked, reason):
        decisions.append(Decision(rule, index, marked, reason))
        if marked:
            # A one-sound instruction may satisfy both initial and final
            # conditions. Keep both decisions and designate the sound once.
            if not any(m.index == index for m in markers):
                markers.append(Marker(index, sounds[index], rule))

    for i in form.nasalized:
        decide("1.3.2", i, True, "Nasalized vowel in the instruction form")

    first = sounds[0]
    if form.kind == "dhatu" and sounds[:2] in ROOT_PREFIXES:
        if form.retain_initial:
            decide("1.3.5", 0, False, form.retain_initial)
        else:
            for i in (0,1):
                decide("1.3.5", i, True, "Initial root marker sequence")
    elif form.kind == "pratyaya":
        rule = ("1.3.6" if first == "ṣ" else
                "1.3.7" if first in CU_TU else
                "1.3.8" if first in LA_SHA_KU else None)
        if rule:
            if form.retain_initial:
                decide(rule, 0, False, form.retain_initial)
            elif rule == "1.3.8" and form.suffix_class == "taddhita":
                decide(rule, 0, False, "Taddhita suffix excluded by 1.3.8")
            else:
                decide(rule, 0, True, "Initial sound of a suffix")

    last = sounds[-1]
    if last in CONSONANTS:
        i = len(sounds)-1
        if form.suffix_class == "vibhakti" and last in TU_SM:
            decide("1.3.4", i, False, "Final tusma sound of a vibhakti")
        else:
            decide("1.3.3", i, True, "Final consonant in the instruction form")
    return Identification(tuple(markers), tuple(decisions))


def delete_markers(form: Upadesa) -> tuple[str, ...]:
    from .grammar_vm import core_grammar
    indices = {m.index for m in identify(form).markers}
    tagged = tuple("it:"+s if i in indices else s for i,s in enumerate(form.sounds))
    result, _ = core_grammar().run(tagged, context={"domain":"affix"})
    return result
