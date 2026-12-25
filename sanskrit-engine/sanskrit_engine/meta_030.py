"""Source-bounded grammatical reasoning, not autonomous semantic analysis.

The functions implement typed inputs/outputs for the selected Kāśikā readings.
No unknown lexical meaning, derivation or exception is inferred.
"""
from dataclasses import dataclass
from types import MappingProxyType


@dataclass(frozen=True)
class NominalFeatures:
    gender: str
    number: str


# 1.2.53: established usage, not mechanically inferred from the source noun.
_CONVENTIONAL = MappingProxyType({
    "पञ्चालाः": NominalFeatures("masculine", "plural"),
    "वरणाः": NominalFeatures("masculine", "plural"),
    "आपः": NominalFeatures("feminine", "plural"),
    "दाराः": NominalFeatures("masculine", "plural"),
    "सिकताः": NominalFeatures("feminine", "plural"),
})

def conventional_features(form):
    return _CONVENTIONAL.get(form)


@dataclass(frozen=True)
class NameDerivation:
    form: str
    affixes: tuple[str, ...]


def conventional_derivation(form, *, relationship_attested: bool):
    """1.2.54: use a conventional place name without inventing taddhita/lup."""
    if form in {"पञ्चालाः", "वरणाः"} and relationship_attested is False:
        return NameDerivation(form, ())
    return None


@dataclass(frozen=True)
class YogaHypothesis:
    predicts_absence: bool
    observed_usage: bool
    counterexample: bool


def evaluate_yoga_hypothesis(*, relationship_present: bool, usage_attested: bool):
    """1.2.55: test the claim that the etymological relation is necessary."""
    if type(relationship_present) is not bool or type(usage_attested) is not bool:
        raise TypeError("explicit observed facts required")
    absent = not relationship_present
    return YogaHypothesis(absent, usage_attested, absent and usage_attested)


# 1.2.56: the whole conventional referent, not a head/modifier alone.
_MEANINGS = MappingProxyType({
    "राजपुरुष": ("person", "associated_with", "king"),
    "औपगव": ("offspring", "descendant_of", "उपगु"),
})

def conventional_meaning(lexeme):
    return _MEANINGS.get(lexeme)


# 1.2.57: established sense; no invented midnight definition.
_USAGE = MappingProxyType({
    ("अद्य", "time"): "today",
    ("श्वः", "time"): "tomorrow",
    ("ह्यः", "time"): "yesterday",
    ("उपसर्जन", "relative_role"): "non_principal",
})

def usage_meaning(lexeme, *, domain):
    return _USAGE.get((lexeme, domain))


@dataclass(frozen=True)
class NominalMember:
    base: str
    gender: str
    form: str


# Attested example 1.2.69, the only differences here are gender endings.
_WHITE = MappingProxyType({
    "masculine": "शुक्लः",
    "feminine": "शुक्ला",
    "neuter": "शुक्लम्",
})


@dataclass(frozen=True)
class Retention:
    base: str
    features: NominalFeatures


def mixed_gender_retention(members):
    """1.2.69: neuter retained with optional singular-number treatment.

    A bounded homogeneous śukla paradigm. Each member denotes one entity.
    The competing number follows referent count, not the count of surface stems.
    """
    members = tuple(members)
    if len(members) < 2 or any(not isinstance(m, NominalMember) for m in members):
        return ()
    if any(m.base != "शुक्ल" or _WHITE.get(m.gender) != m.form for m in members):
        return ()
    genders = {m.gender for m in members}
    if "neuter" not in genders or len(genders) < 2:
        return ()
    number = "dual" if len(members) == 2 else "plural"
    return tuple(Retention("शुक्ल", NominalFeatures("neuter", n))
                 for n in ("singular", number))


# 2.4.19 is an inherited domain, not an unconditional gender assignment.
_NEUTER_SCOPE = frozenset(f"2.4.{n}" for n in range(20,26))

def neuter_domain(reader, *, compound_kind, negative=False, karmadharaya=False):
    if (reader in _NEUTER_SCOPE and compound_kind == "tatpurusha"
            and not negative and not karmadharaya):
        return "neuter"
    return None


_TIMES = frozenset(("past", "present", "future"))

def temporal_licence(affix_time, main_time, *, relation):
    """3.4.1: dependent qualifier may be relative to the qualified predicate."""
    return (affix_time in _TIMES and main_time in _TIMES
            and affix_time != main_time and relation == "qualifier_to_qualified")


def repeated_root(first_root, *, governing_rule):
    """3.4.4: repeat the root selected under 3.4.2, not a synonym."""
    if governing_rule == "3.4.2" and isinstance(first_root,str) and first_root:
        return first_root
    return None


# 3.4.5: limited to the source's eating/drinking and wandering examples.
_COMMON_ROOT = MappingProxyType({
    "भुज्": "अभ्यवहृ",
    "पा": "अभ्यवहृ",
    "खाद्": "अभ्यवहृ",
    "अट्": "अट्",
})

def coordinated_root(roots, *, governing_rule):
    roots = tuple(roots)
    if governing_rule != "3.4.3" or len(roots) < 2:
        return None
    common = {_COMMON_ROOT.get(r) for r in roots}
    return next(iter(common)) if len(common) == 1 and None not in common else None


_KARAKAS = frozenset(("kartr","karman","karana","sampradana","apadana","adhikarana"))

def unadi_role_eligible(role, *, affix_family):
    """3.4.75: eligibility only, not derivational licensing of every Uṇādi."""
    return affix_family == "unadi" and role in _KARAKAS - {"sampradana","apadana"}


# 4.2.66: known Vedic titles; Yājñavalkya is expressly outside this branch.
_VEDIC_TITLES = MappingProxyType({
    "कठ": "chandas",
    "मौद": "chandas",
    "पैप्पलाद": "chandas",
    "ताण्डिन्": "brahmana",
    "ऐतरेयिन्": "brahmana",
})

def prokta_subject_use(title, *, text_type, derivation):
    if _VEDIC_TITLES.get(title) == text_type and title in _VEDIC_TITLES and derivation == "prokta":
        return ("studies", "knows")
    return ()


# 5.3.119: distinguish affix identity from an identical surface suffix.
# 5.3.113 also introduces ñya after cphañ; cphañ itself is not designated here.
_TADRAJA = MappingProxyType({
    "5.3.112": frozenset(("ञ्य",)),
    "5.3.113": frozenset(("ञ्य",)),
    "5.3.114": frozenset(("ञ्यट्",)),
    "5.3.115": frozenset(("टेण्यण्",)),
    "5.3.116": frozenset(("छ",)),
    "5.3.117": frozenset(("अण्","अञ्")),
    "5.3.118": frozenset(("यञ्",)),
})

def tadraja(affix, *, introduced_by):
    return "तद्राज" if affix in _TADRAJA.get(introduced_by,()) else None
