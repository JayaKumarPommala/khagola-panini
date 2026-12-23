"""Small digital reference seed. Texts remain unreviewed against manuscripts."""
from .registry import Rule

VERSION = "digital-sutra-reference-2"
TEXTS = {
    "6.1.72":"saṃhitāyām",
    "6.1.77":"iko yaṇaci",
    "6.1.78":"eco 'yavāyāvaḥ",
    "6.1.87":"ād guṇaḥ",
    "6.1.88":"vṛddhir eci",
    "6.1.101":"akaḥ savarṇe dīrghaḥ",
    "7.1.19":"napuṃsakāc ca",
    "7.1.20":"jaśśasoḥ śiḥ",
    "7.1.24":"ato 'm",
    "7.1.72":"napuṃsakasya jhalacaḥ",
    "8.2.39":"jhalāṃ jaśo ’nte",
    "8.4.40":"stoḥ ścunā ścuḥ",
    "8.4.55":"khari ca",
    "6.4.8":"sarvanāmasthāne ca asambuddhau",
}

def rules():
    for rule_id, text in TEXTS.items():
        path = rule_id.replace(".","/")
        yield Rule(VERSION,rule_id,text,"Digital sūtra reference, bhagavadgita.org.in",
                   "https://www.bhagavadgita.org.in/panini/"+path,
                   evidence="unreviewed")

def install(db):
    from .corpus import register_version, register_rule
    register_version(db,VERSION,"Selected digital reference readings; manuscript review pending")
    for rule in rules():
        register_rule(db,rule)

def install_vowel_policy(db):
    from . import corpus
    from .rule_scope import VOWEL_SCOPE
    from .paribhasha import VOWEL_PRECEDENCE
    install(db)
    # Curated for the existing bounded vowel-junction implementation.
    for rule in ("6.1.72","6.1.77","6.1.78"):
        scope = VOWEL_SCOPE._scopes[rule]
        corpus.set_scope(db,VERSION,scope)
    from dataclasses import replace
    for ground in VOWEL_PRECEDENCE.grounds:
        # The winning rule is the registry locator for this exception.
        corpus.add_ground(db,VERSION,replace(ground,source=ground.winner))
