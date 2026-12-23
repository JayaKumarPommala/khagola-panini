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
    seed.install(db)
    run = corpus.create_run(db,seed.VERSION,label)
    corpus.add_word(db,run,0,result.left+" + "+result.right,
                    result.left+" + "+result.right,FeatureBundle())
    events = tuple(Event(s.rule,"Vowel junction; support: " +
                         ",".join(s.supporting_rules) + "; precedence: " +
                         ",".join(d.winner+" > "+d.defeated for d in s.precedence),
                         " ".join(s.input)," ".join(s.output)) for s in result.steps)
    corpus.save_trace(db,run,0,events)
    return run
