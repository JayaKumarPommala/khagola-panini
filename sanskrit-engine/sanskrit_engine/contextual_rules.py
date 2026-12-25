"""Native, bounded semantic kāraka and governed vibhakti rules.

The typed arguments express a caller's established syntactic/semantic facts,
not rule IDs or requested answers. Lexical roots use normalized IAST. Results
are licensed alternatives, not an automatic analysis of a surface sentence.
No rule applies when explicitly required context is missing.
"""
from dataclasses import dataclass
from .karaka import CaseDecision, CaseOption

ROLES=frozenset(("kartṛ","karman","karaṇa","sampradāna","apādāna","adhikaraṇa","other"))
CASES=frozenset(("nominative","accusative","instrumental","dative","ablative","genitive","locative","vocative"))

@dataclass(frozen=True)
class Context:
    relation: str
    root: str = ""
    prefixes: tuple = ()
    governor: str = ""
    affix: str = ""
    role: str = "other"
    expressed: bool = False
    gender: str = "unspecified"
    register: str = "classical"
    causative: bool = False
    prior_causative: bool = False
    vedic_license: str = ""
    selected_instrument: bool = False
    evidence: str = ""
    available_cases: frozenset = CASES

    def __post_init__(self):
        if not self.relation or not self.evidence.strip():
            raise ValueError("explicit semantic relation and evidence required")
        if self.role not in ROLES or self.gender not in ("masculine","feminine","neuter","unspecified"):
            raise ValueError("unknown role or gender")
        if self.register not in ("classical","vedic","brahmana"):
            raise ValueError("unknown grammatical register")
        if any(type(v) is not bool for v in (self.expressed,self.causative,self.prior_causative,self.selected_instrument)):
            raise ValueError("explicit Boolean context required")
        if not isinstance(self.prefixes,tuple) or not all(isinstance(v,str) and v for v in self.prefixes):
            raise ValueError("ordered prefix tuple expected")
        if not isinstance(self.available_cases,frozenset) or not self.available_cases <= CASES:
            raise ValueError("available morphological cases must be a known frozenset")


@dataclass(frozen=True)
class Roles:
    rule: str
    alternatives: tuple[tuple[str,...],...]
    evidence: str


def _root(c,*roots):return c.root in roots
def _prefixed(c,*prefixes):return c.prefixes in tuple((p,) for p in prefixes)

# Role assignments have lexical and relational predicates separately. Each
# row is one independently licensed context; the general role path is not
# inferred by this table. Unlisted lexical senses remain deferred.
ROLE_RULES = (
    ("1.4.26",lambda c:_root(c,"ji") and _prefixed(c,"parā") and c.relation=="unbearable_obstacle",(("apādāna",),)),
    ("1.4.27",lambda c:_root(c,"vṛ","rudh") and c.relation=="desired_object_protected_from_obstacle",(("apādāna",),)),
    ("1.4.28",lambda c:c.relation=="person_from_whom_disappearance_is_desired",(("apādāna",),)),
    ("1.4.29",lambda c:c.relation=="teacher_in_formal_instruction",(("apādāna",),)),
    ("1.4.30",lambda c:_root(c,"jan") and c.relation=="material_source_of_birth",(("apādāna",),)),
    ("1.4.31",lambda c:_root(c,"bhū") and c.relation=="origin_of_emergence",(("apādāna",),)),
    ("1.4.34",lambda c:_root(c,"ślāgh","hnu","sthā","śap") and c.relation=="intended_to_be_informed",(("sampradāna",),)),
    ("1.4.39",lambda c:_root(c,"rādh","īkṣ") and c.relation=="destiny_inquiry_target",(("sampradāna",),)),
    ("1.4.40",lambda c:_root(c,"śru") and _prefixed(c,"prati","ā") and c.relation=="prior_action_agent",(("sampradāna",),)),
    ("1.4.41",lambda c:_root(c,"gṝ") and _prefixed(c,"anu","prati") and c.relation=="prior_action_agent",(("sampradāna",),)),
    ("1.4.43",lambda c:_root(c,"div") and c.selected_instrument and c.relation=="gaming_instrument",(("karaṇa","karman"),)),
    ("1.4.44",lambda c:c.selected_instrument and c.relation=="fixed_term_hiring_payment",(("karaṇa",),("sampradāna",))),
    ("1.4.46",lambda c:_root(c,"śī","sthā","ās") and _prefixed(c,"adhi") and c.relation=="locus_of_action",(("karman",),)),
    ("1.4.47",lambda c:_root(c,"viś") and c.prefixes==("abhi","ni") and c.relation=="locus_of_action",(("karman",),)),
    ("1.4.48",lambda c:_root(c,"vas") and _prefixed(c,"upa","anu","adhi","ā") and c.relation=="locus_of_action",(("karman",),)),
    ("1.4.51",lambda c:_root(c,"duh","yāc","pac","daṇḍ","rudh","prach","ci","brū","śās","ji","math","muṣ") and c.relation=="secondary_object_not_designated_elsewhere",(("karman",),)),
    ("1.4.53",lambda c:_root(c,"hṛ","kṛ") and c.causative and not c.prior_causative and c.relation=="causee_agent",(("karman",),("kartṛ",))),
)

def contextual_roles(ctx):
    if not isinstance(ctx,Context):raise ValueError("typed context required")
    return tuple(Roles(rid,out,ctx.evidence) for rid,predicate,out in ROLE_RULES if predicate(ctx))


@dataclass(frozen=True)
class Particle:
    form: str
    relation: str
    rule: str

# 1.4.83 is the heading; only actual distinctive conditions are mapped.
# Each of these predicates licenses karmapravacanīya in the stated sense.
PARTICLES = {
    ("anu","characteristic_sign"):"1.4.84",
    ("anu","instrumental_sense"):"1.4.85",
    ("anu","inferiority"):"1.4.86",
    ("upa","superiority"):"1.4.87",("upa","inferiority"):"1.4.87",
    ("apa","exclusion"):"1.4.88",("pari","exclusion"):"1.4.88",
    ("ā","boundary_limit"):"1.4.89",
    **{(p,s):"1.4.90" for p in ("prati","pari","anu") for s in
       ("characteristic_sign","state_description","share","distribution") if (p,s)!=("anu","characteristic_sign")},
    ("abhi","characteristic_sign"):"1.4.91",
    ("abhi","state_description"):"1.4.91",("abhi","distribution"):"1.4.91",
    ("prati","substitution_reference"):"1.4.92",("prati","exchange_reference"):"1.4.92",
    ("adhi","nonsemantic_particle"):"1.4.93",("pari","nonsemantic_particle"):"1.4.93",
    ("su","praise"):"1.4.94",
    ("ati","praise"):"1.4.95",("ati","transgression"):"1.4.95",
    **{("api",s):"1.4.96" for s in ("possibility","concession","censure","aggregation")},
    ("adhi","lordship"):"1.4.97",
}
def particle_designation(form,relation):
    rid=PARTICLES.get((form,relation))
    return Particle(form,relation,rid) if rid else None


def _case(c,rid,choices):
    opts=tuple(CaseOption(case,("2.3.1",rid),c.evidence) for case in choices if case in c.available_cases)
    return CaseDecision("assigned" if opts else "deferred",opts,c.evidence,c.role)

def particle_case(ctx):
    """2.3.8–11 select case from linked, designated particle and meaning."""
    if not isinstance(ctx,Context):raise ValueError("typed context required")
    if ctx.expressed:return None
    designation=particle_designation(ctx.governor,ctx.relation)
    if designation is None:return None
    if ctx.relation in ("superiority","lordship"):
        return _case(ctx,"2.3.9",("locative",))
    if ctx.relation in ("exclusion","boundary_limit"):
        return _case(ctx,"2.3.10",("ablative",))
    if ctx.relation in ("substitution_reference","exchange_reference"):
        return _case(ctx,"2.3.11",("ablative",))
    # Restrict general governance to particles whose link to the nominal
    # is established; independent exclamatory/nondesignating uses deferred.
    if ctx.relation in ("nonsemantic_particle","praise","possibility","concession","censure","aggregation","thing"):
        return None
    return _case(ctx,"2.3.8",("accusative",))


# Case prescriptions for explicitly linked constructions. The conditions are
# bounded subsets; do not assume every semantic use of the listed root/word.
CASE_RULES = (
    ("2.3.3",lambda c:c.register=="vedic" and _root(c,"hu") and c.role=="karman" and c.relation=="vedic_hu_object",("accusative","instrumental")),
    ("2.3.4",lambda c:c.governor in ("antarā","antareṇa") and c.relation=="governed_nominal",("accusative",)),
    ("2.3.7",lambda c:c.relation=="intervening_duration_or_distance_between_karakas",("locative","ablative")),
    ("2.3.14",lambda c:c.relation=="object_of_implied_infinitive" and c.affix=="kriyārtha_upapada",("dative",)),
    ("2.3.15",lambda c:c.relation=="purpose" and c.affix=="action_noun_tum_equivalent",("dative",)),
    ("2.3.17",lambda c:_root(c,"man") and c.relation=="disdain_inanimate_object" and c.role=="karman",("accusative","dative")),
    ("2.3.20",lambda c:c.relation=="body_part_defect_identifies_person",("instrumental",)),
    ("2.3.22",lambda c:_root(c,"jñā") and _prefixed(c,"sam") and c.role=="karman" and c.relation=="recognition_object",("accusative","instrumental")),
    ("2.3.24",lambda c:c.relation=="debt_as_nonagent_cause" and c.role!="kartṛ",("ablative",)),
    ("2.3.25",lambda c:c.relation=="quality_as_cause" and c.gender in ("masculine","neuter"),("instrumental","ablative")),
    ("2.3.29",lambda c:c.governor in ("anya","ārāt","itara","ṛte") and c.relation=="exclusion_or_direction_reference",("ablative",)),
    ("2.3.30",lambda c:c.affix=="atas" and c.relation=="direction_reference",("genitive",)),
    ("2.3.31",lambda c:c.affix=="enap" and c.relation=="direction_reference",("accusative","genitive")),
    ("2.3.32",lambda c:c.governor in ("pṛthak","vinā","nānā") and c.relation=="separation_reference",("ablative","instrumental","accusative")),
    ("2.3.33",lambda c:c.governor in ("stoka","alpa","kṛcchra","katipaya") and c.role=="karaṇa" and c.relation=="nonentity_quantity_or_difficulty",("ablative","instrumental")),
    ("2.3.34",lambda c:c.governor in ("dūra","antika") and c.relation=="distance_reference",("ablative","genitive")),
    ("2.3.35",lambda c:c.governor in ("dūra","antika") and c.relation=="nonentity_distance_expression",("ablative","instrumental","accusative")),
    ("2.3.37",lambda c:c.relation=="action_marks_time_of_another_action",("locative",)),
    ("2.3.38",lambda c:c.relation=="contemptuous_concurrent_action",("locative","genitive")),
    ("2.3.39",lambda c:c.governor in ("svāmin","īśvara","adhipati","dāyāda","sākṣin","pratibhū","prasūta") and c.relation=="linked_governing_nominal",("locative","genitive")),
    ("2.3.40",lambda c:c.governor in ("āyukta","kuśala") and c.relation=="nonservice_competence_domain",("locative","genitive")),
    ("2.3.41",lambda c:c.relation=="selection_out_of_group",("locative","genitive")),
    ("2.3.42",lambda c:c.relation=="separate_comparison_from_group",("ablative",)),
    ("2.3.43",lambda c:c.governor in ("sādhu","nipuṇa") and c.relation=="honoured_person" and "prati" not in c.prefixes,("locative",)),
    ("2.3.44",lambda c:c.governor in ("prasita","utsuka") and c.relation=="object_of_eagerness",("locative","instrumental")),
    ("2.3.45",lambda c:c.relation=="nakṣatra_date" and c.affix=="lup",("locative","instrumental")),
    ("2.3.51",lambda c:_root(c,"jñā") and c.role=="karaṇa" and c.relation=="nonknowing_sense",("genitive",)),
    ("2.3.52",lambda c:(_root(c,"day") or (_root(c,"i") and c.prefixes==("adhi",))) and c.role=="karman" and c.relation=="remembering_or_compassion",("genitive",)),
    ("2.3.53",lambda c:_root(c,"kṛ") and c.relation=="existing_substrate_receiving_additional_quality",("genitive",)),
    ("2.3.54",lambda c:_root(c,"ruj") and c.role=="karman" and c.relation=="affliction_object_with_action_noun_agent",("genitive",)),
    ("2.3.55",lambda c:_root(c,"nāth") and c.relation=="benediction",("genitive",)),
    ("2.3.56",lambda c:_root(c,"piṣ") and c.role=="karman" and c.relation=="injury_object",("genitive",)),
    ("2.3.57",lambda c:(_root(c,"paṇ") or (_root(c,"hṛ") and c.prefixes==("vi","ava"))) and c.role=="karman" and c.relation=="commercial_transaction_object",("genitive",)),
    ("2.3.58",lambda c:_root(c,"div") and c.relation=="stake_at_play",("genitive",)),
    ("2.3.59",lambda c:_root(c,"div") and bool(c.prefixes) and c.relation=="stake_at_play",("genitive","accusative")),
    ("2.3.60",lambda c:_root(c,"div") and c.register=="brahmana" and c.relation=="stake_at_play",("accusative",)),
    ("2.3.61",lambda c:_root(c,"pra-iṣ","brū") and c.role=="karman" and c.relation=="oblation_object_with_deity_recipient",("genitive",)),
    ("2.3.62",lambda c:c.register=="vedic" and c.vedic_license.strip() and c.role=="sampradāna" and c.relation=="dative_sense",("genitive",)),
    ("2.3.63",lambda c:_root(c,"yaj") and c.role=="karaṇa",("genitive",)),
    ("2.3.64",lambda c:c.affix=="kṛtvasuc" and c.relation=="time_of_repeated_action",("genitive",)),
    ("2.3.65",lambda c:c.affix=="kṛt" and c.role in ("kartṛ","karman") and c.relation=="one_unexpressed_kṛt_argument",("genitive",)),
    ("2.3.66",lambda c:c.affix=="kṛt" and c.role=="karman" and c.relation=="both_agent_object_genitive_eligible",("genitive",)),
    ("2.3.67",lambda c:c.affix=="kta" and c.relation=="present_meaning" and c.role=="kartṛ",("genitive",)),
    ("2.3.68",lambda c:c.affix=="kta" and c.role in ("kartṛ","karman") and c.relation=="locus_denoting_kta",("genitive",)),
    ("2.3.71",lambda c:c.affix=="kṛtya" and c.role=="kartṛ" and c.relation=="agent_of_gerundive",("instrumental","genitive")),
    ("2.3.72",lambda c:c.governor in ("tulya","sadṛśa","sama") and c.relation=="equality_reference",("genitive","instrumental")),
    ("2.3.73",lambda c:c.governor in ("āyuṣya","madra","bhadra","kuśala","sukha","artha","hita") and c.relation=="benedictive_beneficiary",("genitive","dative")),
)

def specific_cases(ctx):
    """Return distinct bounded alternatives, resolving documented overlaps.

    A zero-length result means this module has no supported prescription.
    The caller must not treat that as a universal prohibition.
    """
    if not isinstance(ctx,Context):raise ValueError("typed context required")
    if ctx.expressed:return ()
    particle=particle_case(ctx)
    if particle is not None:return (particle,)
    hits=[(rid,cases) for rid,pred,cases in CASE_RULES if pred(ctx)]
    # Explicit special conditions override the less-specific gambling case.
    if any(r in ("2.3.59","2.3.60") for r,_ in hits):
        hits=[(r,c) for r,c in hits if r!="2.3.58"]
    if any(r=="2.3.60" for r,_ in hits):
        hits=[(r,c) for r,c in hits if r!="2.3.59"]
    return tuple(_case(ctx,rid,choices) for rid,choices in hits)


@dataclass(frozen=True)
class Prohibition:
    rule: str
    blocked: str
    evidence: str


def genitive_prohibition(ctx, *, proposed_rule):
    """2.3.69–70 block only generalized kṛt-genitive prescriptions.

    The niṣṭhā, avyaya and tṛn subsets are implemented here. Kta-specific
    affirmative rules 2.3.67–68 are not blocked by this function.
    """
    if not isinstance(ctx,Context):raise ValueError("typed context required")
    if proposed_rule not in ("2.3.65","2.3.66") or ctx.expressed or ctx.role not in ("kartṛ","karman"):
        return None
    if (ctx.affix=="aka" and ctx.relation=="future_action") or (ctx.affix=="ina" and ctx.relation=="debt_liability"):
        return Prohibition("2.3.70",proposed_rule,ctx.evidence)
    if ctx.affix in ("kta","ktavatU","avyaya","tṛn"):
        return Prohibition("2.3.69",proposed_rule,ctx.evidence)
    return None
