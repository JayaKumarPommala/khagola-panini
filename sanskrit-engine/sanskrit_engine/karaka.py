"""Bounded kāraka designation and case selection.

The caller supplies semantic evidence. A surface case ending alone cannot
establish a kāraka. Special constructions and exceptions must be identified
by the caller before using the ordinary case path.
"""
from dataclasses import dataclass
from .trace import Event
from .registry import FeatureBundle

# Each fact names a grammatical judgment about one participant of one action.
# These are deliberately not inferred from the spelling of a noun or verb.
FACT_RULES = {
    "cause_of_fear_with_fear_predicate": ("apādāna","1.4.25"),
    "pleased_experiencer_with_pleasing_predicate": ("sampradāna","1.4.33"),
    "creditor_in_dhri_construction": ("sampradāna","1.4.35"),
    "desired_with_sprih": ("sampradāna","1.4.36"),
    "anger_target_with_krudh_druh_irshya_asuya": ("sampradāna","1.4.37"),
    "prefixed_krudh_druh_target": ("karman","1.4.38"),
    "stable_reference_at_separation": ("apādāna","1.4.24"),
    "intended_recipient_through_object": ("sampradāna","1.4.32"),
    "most_effective_means": ("karaṇa","1.4.42"),
    "site_of_action": ("adhikaraṇa","1.4.45"),
    "most_desired_object": ("karman","1.4.49"),
    "unwanted_object_equally_connected": ("karman","1.4.50"),
    "independent_doer": ("kartṛ","1.4.54"),
}

@dataclass(frozen=True)
class Fact:
    kind: str
    evidence: str

    def __post_init__(self):
        if self.kind not in FACT_RULES or not self.evidence.strip():
            raise ValueError("known semantic judgment and evidence required")

@dataclass(frozen=True)
class Designation:
    role: str
    rule: str
    evidence: str

def designate(facts):
    """Return all licensed designations, preserving distinct evidence."""
    facts = tuple(facts)
    kinds = {f.kind for f in facts}
    out = []
    for fact in facts:
        # These are explicit special constructions for the same participant.
        if fact.kind == "most_desired_object" and "desired_with_sprih" in kinds:
            continue
        if (fact.kind == "anger_target_with_krudh_druh_irshya_asuya"
                and "prefixed_krudh_druh_target" in kinds):
            continue
        role,rule = FACT_RULES[fact.kind]
        d = Designation(role,rule,fact.evidence)
        if d not in out:
            out.append(d)
    return tuple(out)

ORDINARY_CASE = {
    "karman": ("accusative","2.3.2"),
    "kartṛ": ("instrumental","2.3.18"),
    "karaṇa": ("instrumental","2.3.18"),
    "sampradāna": ("dative","2.3.13"),
    "apādāna": ("ablative","2.3.28"),
    "adhikaraṇa": ("locative","2.3.36"),
}

@dataclass(frozen=True)
class CaseOption:
    case: str
    rules: tuple[str, ...]
    reason: str

@dataclass(frozen=True)
class CaseDecision:
    status: str
    options: tuple[CaseOption, ...]
    evidence: str
    role: str | None = None

def select_case(role, *, expressed, construction, evidence, stem_only=False):
    """Select ordinary case only after expression and exception checks.

    expressed means the role is already denoted by a grammatical device.
    stem_only separately licenses 2.3.46 for the nominal expression.
    construction='motion_destination' requires a movement action and a
    non-road destination of physical motion under 2.3.12. Other special constructions are deferred.
    """
    if role not in ORDINARY_CASE or type(expressed) is not bool or type(stem_only) is not bool:
        raise ValueError("known role and explicit boolean expression status required")
    if not evidence.strip():
        raise ValueError("construction evidence required")
    if construction not in ("ordinary","motion_destination","unresolved"):
        raise ValueError("unknown construction")
    if construction == "unresolved":
        return CaseDecision("deferred",(),evidence,role)
    if expressed:
        if stem_only:
            return CaseDecision("assigned",(CaseOption("nominative",("2.3.46",),
                "Nominal expression limited to stem meaning, gender, measure or number"),),evidence,role)
        return CaseDecision("expressed",(),evidence,role)
    if stem_only:
        raise ValueError("stem_only cannot override an unexpressed role")
    case,rule = ORDINARY_CASE[role]
    if construction == "motion_destination":
        if role != "karman":
            raise ValueError("motion destination must be designated karman")
        return CaseDecision("assigned",(
            CaseOption("accusative",("2.3.1","2.3.2","2.3.12"),"Motion destination, excluding a road"),
            CaseOption("dative",("2.3.1","2.3.12"),"Alternative motion destination case")),evidence,role)
    return CaseDecision("assigned",(CaseOption(case,("2.3.1",rule),
                        "Ordinary unexpressed kāraka"),),evidence,role)

def realize(lexeme, decision, number):
    """Inflect each selected case using a caller-declared nominal paradigm."""
    from .nominals import inflect
    from .neuter import inflect_neuter
    from .feminine import inflect_ap
    paths = {"masculine-a":inflect,"neuter-a":inflect_neuter,"feminine-ap":inflect_ap}
    if lexeme.paradigm not in paths:
        raise ValueError("nominal paradigm required")
    if decision.status != "assigned":
        return ()
    results = []
    for option in decision.options:
        result = paths[lexeme.paradigm](lexeme.lemma,option.case,number)
        results.append((FeatureBundle(case=option.case,number=number),option,result))
    return tuple(results)

SPECIAL = {
    "continuous_time_extent": ("accusative",("2.3.1","2.3.5")),
    "continuous_distance_extent": ("accusative",("2.3.1","2.3.5")),
    "completed_result_time_extent": ("instrumental",("2.3.1","2.3.6")),
    "completed_result_distance_extent": ("instrumental",("2.3.1","2.3.6")),
    "residual_relation": ("genitive",("2.3.50",)),
    "address": ("vocative",("2.3.47",)),
    "subordinate_accompaniment_with_saha": ("instrumental",("2.3.1","2.3.19")),
    "characteristic_of_a_state": ("instrumental",("2.3.1","2.3.21")),
}

def special_case(construction, *, evidence):
    """Apply a separately established special construction.

    For 2.3.6 the action's result must be attained. The extent must be
    continuous, and the relevant ordinary alternatives must be excluded.
    """
    if construction not in SPECIAL or not evidence.strip():
        raise ValueError("known special construction and evidence required")
    case,rules = SPECIAL[construction]
    return CaseDecision("assigned",(CaseOption(case,rules,construction),),evidence)

def governed_case(governor, *, licensed, evidence):
    """2.3.16 in its licensed sense, including the restricted use of alam."""
    if governor not in ("namaḥ","svasti","svāhā","svadhā","alam","vaṣaṭ"):
        raise ValueError("unsupported governor")
    if type(licensed) is not bool or not evidence.strip():
        raise ValueError("explicit licensing and evidence required")
    if not licensed:
        return CaseDecision("deferred",(),evidence)
    return CaseDecision("assigned",(CaseOption("dative",("2.3.16",),
                        "Licensed relation to "+governor),),evidence)

CAUSATIVE_CLASSES = frozenset(("motion","cognition","consumption","speech-object","intransitive"))

def causative_roles(root_class, *, evidence):
    """Bounded 1.4.52/55 assignment for an established causative construction.

    The root's semantic class and the original agent must be independently
    established. Other classes and exceptions are deferred.
    """
    if not evidence.strip():
        raise ValueError("causative evidence required")
    if root_class not in CAUSATIVE_CLASSES:
        return ()
    return (
        ("instigator",Designation("hetu","1.4.55",evidence)),
        ("instigator",Designation("kartṛ","1.4.55",evidence)),
        ("original_agent",Designation("karman","1.4.52",evidence)),
    )

def cause_case(*, explicit_hetu_word, pronoun, evidence):
    """Distinguish ordinary cause from grammatical causative hetu.

    The caller establishes the causal interpretation and the use of the
    word hetu. The pronoun alternative is limited to the 2.3.26 context.
    """
    if type(explicit_hetu_word) is not bool or type(pronoun) is not bool or not evidence.strip():
        raise ValueError("explicit context and evidence required")
    if not explicit_hetu_word:
        return CaseDecision("assigned",(CaseOption("instrumental",("2.3.1","2.3.23"),
                            "Ordinary cause"),),evidence)
    options = [CaseOption("genitive",("2.3.26",),"Cause with explicit hetu")]
    if pronoun:
        options.append(CaseOption("instrumental",("2.3.26","2.3.27"),
                                  "Pronominal alternative"))
    return CaseDecision("assigned",tuple(options),evidence)
