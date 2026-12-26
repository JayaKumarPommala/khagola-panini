"""Only rules with explicit bounded executable handlers are listed here.

A rule may have additional unimplemented uses. Trace-only references and
structural definitions are not counted as executable handlers.
"""
HANDLERS = {
    "1.1.1": "designations.designation: vṛddhi in the supported vowel inventory",
    "1.1.2": "designations.designation: guṇa in the supported vowel inventory",
    "1.2.45": "samjna.pratipadika: meaningful non-root non-affix",
    "1.2.46": "samjna.pratipadika: kṛt, taddhita and compounds",
    "1.4.10": "samjna.weight: short vowel without cluster",
    "1.4.11": "samjna.weight: vowel before cluster",
    "1.4.12": "samjna.weight: long vowel",
    "1.4.13": "samjna.anga: prescribed suffix base",
    "1.4.14": "samjna.pada: final suP or tiṄ",
    "1.4.21": "samjna.number_tag: literal plural",
    "1.4.22": "samjna.number_tag: literal dual or singular",
    "1.1.4": "designations.grade_before: block grade when root deletion before ārdhadhātuka is established",
    "1.1.5": "designations.grade_before: block grade before kit, git or ṅit suffixes",
    "1.1.6": "designations.grade_before: block grade for dīdhī, vevī and the iṭ augment",
    "1.1.46": "augments.attach: place ṭit and kit augments",
    "1.1.47": "augments.attach: place mit augment after final vowel",
    "1.1.64": "positions.ti: final vowel and following phonemes",
    "1.1.65": "positions.upadha: penultimate phoneme",
    "1.3.2": "it_rules.identify: declared nasalized vowels",
    "1.3.3": "it_rules.identify: final consonant in a typed instruction",
    "1.3.4": "it_rules.identify: retain final tusma in vibhakti",
    "1.3.5": "it_rules.identify: initial ñi, ṭu, ḍu in a typed dhātu",
    "1.3.6": "it_rules.identify: initial ṣ of a suffix",
    "1.3.7": "it_rules.identify: initial cuṭū of a suffix with explicit retention",

    "1.3.8": "it_rules.identify: initial laśaku of a suffix excluding taddhita",
    "1.3.9": "affixes.strip_markers: deletion of designated it sounds",
    "1.4.24": "karaka.designate: stable reference at separation",
    "1.4.25": "karaka.designate: cause of fear",
    "1.4.32": "karaka.designate: intended recipient",
    "1.4.33": "karaka.designate: pleased experiencer",
    "1.4.35": "karaka.designate: creditor in dhṛ construction",
    "1.4.36": "karaka.designate: desired with spṛh",
    "1.4.37": "karaka.designate: target of anger and related predicates",
    "1.4.38": "karaka.designate: prefixed krudh and druh",
    "1.4.42": "karaka.designate: most effective means",
    "1.4.45": "karaka.designate: locus of action",
    "1.4.49": "karaka.designate: most desired object",
    "1.4.50": "karaka.designate: unwanted equally connected object",
    "1.4.52": "karaka.causative_roles: causee in specified root classes",
    "1.4.54": "karaka.designate: independent doer",
    "1.4.55": "karaka.causative_roles: instigator",
    "2.3.2": "karaka.select_case: unexpressed object",
    "2.3.5": "karaka.special_case: continuous extent",
    "2.3.6": "karaka.special_case: completed result and extent",
    "2.3.12": "karaka.select_case: motion destination alternatives",
    "2.3.13": "karaka.select_case: recipient",
    "2.3.16": "karaka.governed_case: licensed governors",
    "2.3.18": "karaka.select_case: agent and instrument",
    "2.3.19": "karaka.special_case: subordinate accompaniment",
    "2.3.21": "karaka.special_case: characteristic of a state",
    "2.3.23": "karaka.cause_case: ordinary cause",
    "2.3.26": "karaka.cause_case: explicit hetu",
    "2.3.27": "karaka.cause_case: pronoun alternative",
    "2.3.28": "karaka.select_case: source",
    "2.3.36": "karaka.select_case: locus",
    "2.3.46": "karaka.select_case: licensed stem-only nominative",
    "2.3.47": "karaka.special_case: address",
    "2.3.50": "karaka.special_case: residual relation",
    "6.1.77": "sandhi.join_tokens: ik before a different vowel",
    "6.1.78": "sandhi.join_tokens: internal ec before vowel",
    "6.1.87": "sandhi.join_tokens: a/ā before supported ik",
    "6.1.101": "sandhi.join_tokens: supported homogeneous vowels",
    "6.1.69": "nominal_derivation.derive: short-a address consonant deletion",
    "6.1.68": "feminine.inflect_ap: singular nominative",
    "6.1.102": "nominal_derivation.derive: selected plural endings",
    "6.1.103": "nominal_derivation.derive: masculine śas substitution",
    "6.1.107": "nominal_derivation.derive: a-stem accusative singular",
    "6.4.3": "nominal_derivation.derive: genitive plural lengthening",
    "6.4.8": "neuter.inflect_neuter: plural strong stem",
    "7.1.9": "nominal_derivation.derive: bhis substitution",
    "7.1.12": "nominal_derivation.derive: selected a-stem endings",
    "7.1.13": "nominal_derivation.derive: dative singular",
    "7.1.18": "feminine.inflect_ap: dual ī",
    "7.1.19": "neuter.inflect_neuter: dual ī",
    "7.1.20": "neuter.inflect_neuter: plural śi",
    "7.1.24": "neuter.inflect_neuter: a-stem singular",
    "7.1.54": "nominal_derivation.derive and feminine.inflect_ap: genitive plural",
    "7.1.72": "neuter.inflect_neuter: num in plural",
    "7.3.101": "verbs.conjugate: thematic lengthening in first person",
    "7.3.102": "nominal_derivation.derive: selected yañ endings",
    "7.3.103": "nominal_derivation.derive: selected jhal plural endings",
    "7.3.104": "nominal_derivation.derive: os",
    "7.3.105": "feminine.inflect_ap: instrumental singular and os",
    "7.3.106": "feminine.inflect_ap: address singular",
    "7.3.113": "feminine.inflect_ap: selected ṅit endings",
    "7.3.116": "feminine.inflect_ap: locative singular",
    "8.2.66": "tripadi.pause_final_s: final s to ru in supported path",
    "8.3.15": "tripadi.pause_final_s: final r to visarga at pause",
    "8.3.59": "nominal_derivation.derive: locative plural retroflexion",
    "8.4.1": "natva.apply_natva: adjacent trigger",
    "8.4.2": "natva.apply_natva: permitted intervening sounds",
    "8.4.37": "natva.apply_natva: block final n",
    "8.2.39": "stop_sandhi.join_stops: bounded pada-final stops",
    "8.4.40": "stop_sandhi.join_stops: dental before palatal stop",
    "8.4.55": "stop_sandhi.join_stops: supported stops before khar",
}

# Native 0.25.0: exact catalogue text and tests are frozen in data/native_extension_025.tsv.
HANDLERS.update({
    "1.1.3": "metarules.grade_ik: bounded explicit-context operation",
    "1.1.7": "metarules.consonant_clusters: bounded explicit-context operation",
    "1.1.8": "metarules.nasal_designation: bounded explicit-context operation",
    "1.1.9": "metarules.savarna_pair: bounded explicit-context operation",
    "1.1.10": "metarules.savarna_pair: bounded explicit-context operation",
    "1.1.44": "metarules.optional_instruction: bounded explicit-context operation",
    "1.1.45": "metarules.samprasarana: bounded explicit-context operation",
    "1.1.48": "metarules.ec_shortening: bounded explicit-context operation",
    "1.1.49": "metarules.instruction_target: bounded explicit-context operation",
    "1.1.50": "metarules.closest_substitute: bounded explicit-context operation",
    "1.1.51": "metarules.grade_ik: bounded explicit-context operation",
    "1.1.54": "metarules.replace_initial: bounded explicit-context operation",
    "1.1.56": "metarules.retained_features: bounded explicit-context operation",
    "1.1.60": "metarules.lopa: bounded explicit-context operation",
    "1.1.61": "metarules.lopa: bounded explicit-context operation",
    "1.1.62": "metarules.affix_effect: bounded explicit-context operation",
    "1.1.63": "metarules.affix_effect: bounded explicit-context operation",
    "1.1.66": "metarules.instruction_target: bounded explicit-context operation",
    "1.1.67": "metarules.instruction_target: bounded explicit-context operation",
    "1.1.68": "metarules.expression_matches: bounded explicit-context operation",
    "1.1.69": "metarules.eligible_savarna: bounded explicit-context operation",
    "1.1.70": "metarules.tapara: bounded explicit-context operation",
    "1.1.71": "metarules.pratyahara: bounded explicit-context operation",
    "1.1.72": "metarules.ending_target: bounded explicit-context operation",
    "1.2.27": "metarules.vowel_quantity: bounded explicit-context operation",
    "1.2.28": "metarules.vowel_quantity: bounded explicit-context operation",
    "1.2.29": "metarules.accent_designation: bounded explicit-context operation",
    "1.2.30": "metarules.accent_designation: bounded explicit-context operation",
    "1.2.31": "metarules.accent_designation: bounded explicit-context operation",
    "1.2.32": "metarules.svarita_initial: bounded explicit-context operation",
    "1.2.41": "metarules.aprkta: bounded explicit-context operation",
    "1.2.43": "metarules.upasarjana: bounded explicit-context operation",
    "1.3.10": "metarules.yathasamkhya: bounded explicit-context operation",
    "1.4.2": "paribhasha.equal_strength_pair: bounded explicit-context operation",
    "1.4.26": "contextual_rules.contextual_roles: bounded explicit-context operation",
    "1.4.27": "contextual_rules.contextual_roles: bounded explicit-context operation",
    "1.4.28": "contextual_rules.contextual_roles: bounded explicit-context operation",
    "1.4.29": "contextual_rules.contextual_roles: bounded explicit-context operation",
    "1.4.30": "contextual_rules.contextual_roles: bounded explicit-context operation",
    "1.4.31": "contextual_rules.contextual_roles: bounded explicit-context operation",
    "1.4.34": "contextual_rules.contextual_roles: bounded explicit-context operation",
    "1.4.39": "contextual_rules.contextual_roles: bounded explicit-context operation",
    "1.4.40": "contextual_rules.contextual_roles: bounded explicit-context operation",
    "1.4.41": "contextual_rules.contextual_roles: bounded explicit-context operation",
    "1.4.43": "contextual_rules.contextual_roles: bounded explicit-context operation",
    "1.4.44": "contextual_rules.contextual_roles: bounded explicit-context operation",
    "1.4.46": "contextual_rules.contextual_roles: bounded explicit-context operation",
    "1.4.47": "contextual_rules.contextual_roles: bounded explicit-context operation",
    "1.4.48": "contextual_rules.contextual_roles: bounded explicit-context operation",
    "1.4.51": "contextual_rules.contextual_roles: bounded explicit-context operation",
    "1.4.53": "contextual_rules.contextual_roles: bounded explicit-context operation",
    "1.4.84": "contextual_rules.particle_designation: bounded explicit-context operation",
    "1.4.85": "contextual_rules.particle_designation: bounded explicit-context operation",
    "1.4.86": "contextual_rules.particle_designation: bounded explicit-context operation",
    "1.4.87": "contextual_rules.particle_designation: bounded explicit-context operation",
    "1.4.88": "contextual_rules.particle_designation: bounded explicit-context operation",
    "1.4.89": "contextual_rules.particle_designation: bounded explicit-context operation",
    "1.4.90": "contextual_rules.particle_designation: bounded explicit-context operation",
    "1.4.91": "contextual_rules.particle_designation: bounded explicit-context operation",
    "1.4.92": "contextual_rules.particle_designation: bounded explicit-context operation",
    "1.4.93": "contextual_rules.particle_designation: bounded explicit-context operation",
    "1.4.94": "contextual_rules.particle_designation: bounded explicit-context operation",
    "1.4.95": "contextual_rules.particle_designation: bounded explicit-context operation",
    "1.4.96": "contextual_rules.particle_designation: bounded explicit-context operation",
    "1.4.97": "contextual_rules.particle_designation: bounded explicit-context operation",
    "1.4.101": "metarules.ting_designations: bounded explicit-context operation",
    "1.4.102": "metarules.ting_designations: bounded explicit-context operation",
    "1.4.103": "metarules.sup_designations: bounded explicit-context operation",
    "1.4.104": "metarules.ting_designations: bounded explicit-context operation",
    "1.4.105": "metarules.verb_person: bounded explicit-context operation",
    "1.4.107": "metarules.verb_person: bounded explicit-context operation",
    "1.4.108": "metarules.verb_person: bounded explicit-context operation",
    "1.4.109": "metarules.speech_boundary: bounded explicit-context operation",
    "1.4.110": "metarules.speech_boundary: bounded explicit-context operation",
    "2.3.3": "contextual_rules.specific_cases: bounded explicit-context operation",
    "2.3.4": "contextual_rules.specific_cases: bounded explicit-context operation",
    "2.3.7": "contextual_rules.specific_cases: bounded explicit-context operation",
    "2.3.8": "contextual_rules.particle_case: bounded explicit-context operation",
    "2.3.9": "contextual_rules.particle_case: bounded explicit-context operation",
    "2.3.10": "contextual_rules.particle_case: bounded explicit-context operation",
    "2.3.11": "contextual_rules.particle_case: bounded explicit-context operation",
    "2.3.14": "contextual_rules.specific_cases: bounded explicit-context operation",
    "2.3.15": "contextual_rules.specific_cases: bounded explicit-context operation",
    "2.3.17": "contextual_rules.specific_cases: bounded explicit-context operation",
    "2.3.20": "contextual_rules.specific_cases: bounded explicit-context operation",
    "2.3.22": "contextual_rules.specific_cases: bounded explicit-context operation",
    "2.3.24": "contextual_rules.specific_cases: bounded explicit-context operation",
    "2.3.25": "contextual_rules.specific_cases: bounded explicit-context operation",
    "2.3.29": "contextual_rules.specific_cases: bounded explicit-context operation",
    "2.3.30": "contextual_rules.specific_cases: bounded explicit-context operation",
    "2.3.31": "contextual_rules.specific_cases: bounded explicit-context operation",
    "2.3.32": "contextual_rules.specific_cases: bounded explicit-context operation",
    "2.3.33": "contextual_rules.specific_cases: bounded explicit-context operation",
    "2.3.34": "contextual_rules.specific_cases: bounded explicit-context operation",
    "2.3.35": "contextual_rules.specific_cases: bounded explicit-context operation",
    "2.3.37": "contextual_rules.specific_cases: bounded explicit-context operation",
    "2.3.38": "contextual_rules.specific_cases: bounded explicit-context operation",
    "2.3.39": "contextual_rules.specific_cases: bounded explicit-context operation",
    "2.3.40": "contextual_rules.specific_cases: bounded explicit-context operation",
    "2.3.41": "contextual_rules.specific_cases: bounded explicit-context operation",
    "2.3.42": "contextual_rules.specific_cases: bounded explicit-context operation",
    "2.3.43": "contextual_rules.specific_cases: bounded explicit-context operation",
    "2.3.44": "contextual_rules.specific_cases: bounded explicit-context operation",
    "2.3.45": "contextual_rules.specific_cases: bounded explicit-context operation",
    "2.3.51": "contextual_rules.specific_cases: bounded explicit-context operation",
    "2.3.52": "contextual_rules.specific_cases: bounded explicit-context operation",
    "2.3.53": "contextual_rules.specific_cases: bounded explicit-context operation",
    "2.3.54": "contextual_rules.specific_cases: bounded explicit-context operation",
    "2.3.55": "contextual_rules.specific_cases: bounded explicit-context operation",
    "2.3.56": "contextual_rules.specific_cases: bounded explicit-context operation",
    "2.3.57": "contextual_rules.specific_cases: bounded explicit-context operation",
    "2.3.58": "contextual_rules.specific_cases: bounded explicit-context operation",
    "2.3.59": "contextual_rules.specific_cases: bounded explicit-context operation",
    "2.3.60": "contextual_rules.specific_cases: bounded explicit-context operation",
    "2.3.61": "contextual_rules.specific_cases: bounded explicit-context operation",
    "2.3.62": "contextual_rules.specific_cases: bounded explicit-context operation",
    "2.3.63": "contextual_rules.specific_cases: bounded explicit-context operation",
    "2.3.64": "contextual_rules.specific_cases: bounded explicit-context operation",
    "2.3.65": "contextual_rules.specific_cases: bounded explicit-context operation",
    "2.3.66": "contextual_rules.specific_cases: bounded explicit-context operation",
    "2.3.67": "contextual_rules.specific_cases: bounded explicit-context operation",
    "2.3.68": "contextual_rules.specific_cases: bounded explicit-context operation",
    "2.3.69": "contextual_rules.genitive_prohibition: bounded explicit-context operation",
    "2.3.70": "contextual_rules.genitive_prohibition: bounded explicit-context operation",
    "2.3.71": "contextual_rules.specific_cases: bounded explicit-context operation",
    "2.3.72": "contextual_rules.specific_cases: bounded explicit-context operation",
    "2.3.73": "contextual_rules.specific_cases: bounded explicit-context operation",
})

# Version 0.26: bounded native affix prescriptions and accent proposals.
# These are deliberately separate from end-to-end derivation or reference replay.
def _register_026():
    import csv
    from importlib.resources import files
    for name, handler in (
        ("compound_accent_026.tsv", "compound_accent.propose"),
        ("affix_licensing_026.tsv", "affix_licensing.propose"),
    ):
        path = files("sanskrit_engine").joinpath("data", name)
        with path.open(encoding="utf-8", newline="") as f:
            for row in csv.DictReader(f, delimiter="\t"):
                rid = row["rule_id"]
                if rid in HANDLERS:
                    raise ValueError("duplicate native mapping: " + rid)
                HANDLERS[rid] = handler + ": bounded explicit-context proposal"

_register_026()

# Version 0.27: typed bounded verbal, compound and phonological proposals.
def _register_027():
    from .context_proposals import rules
    for rule in rules():
        if rule.id in HANDLERS:
            raise ValueError("duplicate native mapping: " + rule.id)
        HANDLERS[rule.id] = "context_proposals.propose: bounded explicit-context proposal"

_register_027()

# 0.28: further bounded phonological proposals and explicit scope inheritance.
def _register_028():
    import csv
    from importlib.resources import files
    from .context_proposals_028 import rules
    from .scope_bindings_028 import ranges
    mappings={r.id:"context_proposals_028.propose: bounded explicit-context proposal" for r in rules()}
    for r in ranges():
        if r.rule_id in mappings:raise ValueError("duplicate 0.28 mapping "+r.rule_id)
        mappings[r.rule_id]="scope_bindings_028.inherited: explicit commentary-located scope instruction"
    with files("sanskrit_engine").joinpath("data/meta_028.tsv").open(encoding="utf8",newline="") as f:
        for row in csv.DictReader(f,delimiter="\t"):
            rid=row["rule_id"]
            if rid in mappings:raise ValueError("duplicate 0.28 mapping "+rid)
            mappings[rid]="meta_028."+row["handler"]+": bounded grammatical instruction"
    if set(mappings)&HANDLERS.keys():raise ValueError("duplicate prior mapping")
    HANDLERS.update(mappings)

_register_028()

# 0.29: source-aligned local instructions, explicit adhikara edges and
# rule-specific metarule operations, separate from external reference traces.
def _register_029():
    import csv
    from importlib.resources import files
    from .context_proposals_029 import rules
    from .scope_bindings_029 import scopes
    mappings={r.id:"context_proposals_029.propose: bounded explicit-context proposal" for r in rules()}
    for r in scopes():
        if r.rule_id in mappings:raise ValueError("duplicate 0.29 mapping "+r.rule_id)
        mappings[r.rule_id]="scope_bindings_029.inherited: explicit source-listed scope"
    with files("sanskrit_engine").joinpath("data/meta_029.tsv").open(encoding="utf8",newline="") as f:
        for row in csv.DictReader(f,delimiter="\t"):
            rid=row["rule_id"]
            if rid in mappings:raise ValueError("duplicate 0.29 mapping "+rid)
            mappings[rid]="meta_029."+row["handler"]+": bounded grammatical instruction"
    if set(mappings)&HANDLERS.keys():raise ValueError("duplicate prior mapping")
    HANDLERS.update(mappings)

_register_029()


def _register_030():
    import csv
    from importlib.resources import files
    from .context_proposals_030 import rules
    from . import meta_030
    mappings={r.id:"context_proposals_030.propose: bounded explicit-context proposal" for r in rules()}
    with files("sanskrit_engine").joinpath("data/meta_030.tsv").open(encoding="utf8",newline="") as f:
        for row in csv.DictReader(f,delimiter="\t"):
            rid=row["rule_id"]
            if rid in mappings:raise ValueError("duplicate 0.30 mapping "+rid)
            if not callable(getattr(meta_030,row["handler"],None)):raise ValueError("missing handler "+rid)
            mappings[rid]="meta_030."+row["handler"]+": bounded grammatical reasoning"
    if set(mappings)&HANDLERS.keys():raise ValueError("duplicate prior mapping")
    HANDLERS.update(mappings)

_register_030()

# 0.31: first 500 reference-only IDs, bounded local proposals, not reference replay.
def _register_031():
    from .native_031 import rules
    mappings={r.id:"native_031.propose: bounded explicit-context proposal" for r in rules()}
    if set(mappings)&HANDLERS.keys():raise ValueError("duplicate prior mapping")
    HANDLERS.update(mappings)

_register_031()

# 0.32: next 500 distinct reference-only IDs, not reference replay.
def _register_032():
    from .native_032 import rules
    mappings={r.id:"native_032.propose: bounded explicit-context proposal" for r in rules()}
    if set(mappings)&HANDLERS.keys():raise ValueError("duplicate prior mapping")
    HANDLERS.update(mappings)

_register_032()

# 0.33: next 500 distinct bounded native proposals.
def _register_033():
    from .native_033 import rules
    mappings={r.id:"native_033.propose: bounded explicit-context proposal" for r in rules()}
    if set(mappings)&HANDLERS.keys():raise ValueError("duplicate prior mapping")
    HANDLERS.update(mappings)
_register_033()

# 0.34: final 539 distinct bounded native proposals.
def _register_034():
    from .native_034 import rules
    mappings={r.id:"native_034.propose: bounded explicit-context proposal" for r in rules()}
    if set(mappings)&HANDLERS.keys():raise ValueError("duplicate prior mapping")
    HANDLERS.update(mappings)
_register_034()
