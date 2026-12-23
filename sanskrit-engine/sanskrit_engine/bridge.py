"""Connect supported executable derivations to the versioned corpus store."""
from . import corpus, seed
from .trace import Event
from .registry import FeatureBundle

def save_sandhi(db, result, *, label="vowel junction"):
    """Persist a successful sandhi result using the curated digital seed.

    The source registry is deliberately finite. Unknown rules fail the
    foreign key check instead of being silently invented.
    """
    if result.status != "applied" or result.output is None:
        raise ValueError("only applied results can be stored")
    seed.install_vowel_policy(db)
    run = corpus.create_run(db,seed.VERSION,label)
    corpus.add_word(db,run,0,result.output,
                    result.left+" + "+result.right,FeatureBundle())
    events = tuple(Event(s.rule,"Vowel junction; support: " +
                         ",".join(s.supporting_rules) + "; precedence: " +
                         ",".join(d.winner+" > "+d.defeated for d in s.precedence),
                         " ".join(s.input)," ".join(s.output)) for s in result.steps)
    corpus.save_trace(db,run,0,events)
    return run


def save_stops(db, left, right, *, pada_boundary=False, samhita=False, script="iast"):
    from .stop_sandhi import join_stops
    result = join_stops(left,right,pada_boundary=pada_boundary,samhita=samhita,script=script)
    if result.status != "applied":
        raise ValueError(result.reason)
    seed.install_vowel_policy(db)
    run = corpus.create_run(db,seed.VERSION,"external stop junction")
    corpus.add_word(db,run,0,result.output,left+" + "+right,FeatureBundle())
    corpus.save_trace(db,run,0,result.trace)
    return run

def save_analysis(db, analysis):
    """Persist one lexicon hypothesis with the exact catalogue rule references."""
    from . import catalogue
    known = {s.id for s in catalogue.load()}
    missing = {e.rule for e in analysis.trace} - known
    if missing:
        raise ValueError("uncatalogued rules: " + repr(sorted(missing)))
    catalogue.install(db)
    run = corpus.create_run(db,catalogue.VERSION,analysis.lexeme.source)
    corpus.add_word(db,run,0,analysis.surface,analysis.lexeme.lemma,analysis.features)
    corpus.save_trace(db,run,0,analysis.trace)
    return run
