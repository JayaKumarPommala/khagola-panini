"""Bounded technical designations for explicitly segmented grammatical input."""
from dataclasses import dataclass
from .phonology import VOWELS, CONSONANTS, MARKS

@dataclass(frozen=True)
class Tag:
    name: str
    rule: str
    reason: str

SHORT = frozenset(("a","i","u","ṛ","ḷ"))
LONG = frozenset(VOWELS) - SHORT

def weight(sounds, position):
    """Pāṇinian laghu/guru designation of a vowel in a contiguous segment.

    Anusvāra and visarga contexts are deferred here. Metrical pāda-final
    conventions are outside this grammatical designation.
    """
    sounds = tuple(sounds)
    if not 0 <= position < len(sounds) or sounds[position] not in VOWELS:
        raise ValueError("position must identify a vowel")
    v = sounds[position]
    if v in LONG:
        return Tag("guru","1.4.12","Long vowel")
    after = sounds[position+1:]
    if len(after) >= 2 and after[0] in CONSONANTS and after[1] in CONSONANTS:
        return Tag("guru","1.4.11","Immediately followed by a consonant cluster")
    if after and after[0] in MARKS:
        return None
    return Tag("laghu","1.4.10","Short vowel without an adjacent cluster")

def number_tag(count, *, literal_number):
    """Designate number only for an explicitly literal count."""
    if type(count) is not int or count < 1 or type(literal_number) is not bool:
        raise ValueError("positive integer count and explicit context required")
    if not literal_number:
        return None
    if count > 2:
        return Tag("bahuvacana","1.4.21","More than two")
    return Tag("dvivacana" if count == 2 else "ekavacana","1.4.22","One or two")

def pada(*, final_affix, affix_present):
    """Apply 1.4.14 to an explicitly identified final suffix."""
    if final_affix not in ("suP","tiṄ","other") or type(affix_present) is not bool:
        raise ValueError("explicit affix classification required")
    if not affix_present:
        return None
    if final_affix in ("suP","tiṄ"):
        return Tag("pada","1.4.14","Ends in a suP or tiṄ suffix")
    return None

def pratipadika(*, meaningful, is_dhatu, is_affix, derived_as=None):
    """Use explicit morphological status, not surface shape."""
    if any(type(x) is not bool for x in (meaningful,is_dhatu,is_affix)):
        raise ValueError("explicit morphological status required")
    if derived_as not in (None,"kṛt","taddhita","samāsa"):
        raise ValueError("unknown derivation type")
    if derived_as is not None:
        return Tag("prātipadika","1.2.46","Derived nominal or compound")
    if meaningful and not is_dhatu and not is_affix:
        return Tag("prātipadika","1.2.45","Meaningful non-root, non-affix")
    return None

def anga(*, suffix_prescribed_after, stem_span):
    """Mark the stem beginning before a prescribed suffix, with explicit span."""
    start,stop = stem_span
    if type(suffix_prescribed_after) is not bool or not 0 <= start < stop:
        raise ValueError("valid span and explicit suffix status required")
    return (stem_span,Tag("aṅga","1.4.13","Base before the prescribed suffix")) if suffix_prescribed_after else None
