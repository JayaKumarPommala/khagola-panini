"""Public, auditable paradigm and unaccented-passage interfaces."""
from dataclasses import dataclass, replace
from .grammar_042 import LexicalTinanta, RootRef, compile_request
from .gana_045 import A, P, LAS, PRESENT, gana_profile, derive_gana, stem
from .lexical_native_042 import PE, NU
from .families_046 import dictionary_rows
from .accent_050 import ClauseContext, derive_vedic_clause
from .accent_048 import words
from .concordance_050 import match_vedic_context


@dataclass(frozen=True)
class ParadigmCell:
    request: LexicalTinanta
    source: str
    derivations: tuple


def _thematic(p,voice):
    """An isolated thematic present reveals the stem, not its iṭ class."""
    from .families_046 import EXTRA
    from .gana_045 import PATTERNS
    key = voice,'Lat'
    if not p.cited or 0 not in p.cited.get(key,()):
        return {}
    pat,ops = p.licenses[key]
    if pat.name!='T' or p.gana not in (1,4,6,10):
        return {}
    part = stem(p.base,p.gana,pat.split(ops,0)[0])
    result = {}
    for la,expr in dictionary_rows(p,voice,part):
        if la not in PRESENT:
            break
        name,*ops = expr.split(':')
        k = la,voice,name
        result[la] = (voice,PATTERNS[k] if k in PATTERNS else EXTRA[k],tuple(ops))
    return result


def lakara_paradigm(q, *, model_thematic=False):
    """Enumerate classical cells, preserving unsupported slots and provenance.

    The request supplies root, prayoga and optional pada. The ten lakāras,
    persons and numbers replace the template's corresponding values. Leṭ
    has its own let_paradigm interface. Modeling must be explicitly enabled.
    """
    from . import derive_prakriya
    if not isinstance(q,LexicalTinanta):
        raise ValueError('finite template required')
    compile_request(q)
    if (q.root!=RootRef(q.root.code) or q.chandasi or q.svaras or q.skip_at_agama
            or q.let_stem or q.lakara not in LAS or type(model_thematic) is not bool):
        raise ValueError('bare classical template required')
    if q.prayoga!='Kartari' and q.pada==P:
        raise ValueError('nonagentive paradigm requires ātmanepada')
    voices = (q.pada,) if q.pada else ((P,A) if q.prayoga=='Kartari' else (A,))
    p = gana_profile(q.root.code)
    cells = {}
    for pada in voices:
        v = 'p' if pada==P else 'a'
        extra = _thematic(p,v) if model_thematic and q.prayoga=='Kartari' else {}
        for la in LAS:
            for i in range(1 if q.prayoga=='Bhave' else 9):
                req = replace(q,pada=pada,lakara=la,person=PE[i//3],number=NU[i%3])
                d = derive_prakriya(req)
                if d.completed:
                    source = 'native'
                elif la in extra:
                    d = derive_gana(req,p,extra[la],citation='modeled from thematic 3sg')
                    source = 'thematic-model'
                else:
                    source = 'unsupported'
                cells[pada,la,req.person,req.number] = ParadigmCell(req,source,(d,) if d.completed else ())
    return cells


def derive_vedic_passage(q, *, previous, before, after, previous_finite=False,
                         syntax=ClauseContext()):
    """Use an agreeing textual witness when known, otherwise predict.

    Never require a verse or token identifier. The source label prevents
    recovered accents from being counted as blind inferences.
    """
    if not isinstance(q,LexicalTinanta) or not q.chandasi or not q.svaras:
        raise ValueError('accented Vedic request required')
    compile_request(q)
    previous,before,after = (tuple(words(x)) for x in (previous,before,after))
    if q.prayoga=='Kartari' and not (q.root.prefixes or q.root.sanadi or q.root.artha
                                      or q.root.gatis or q.skip_at_agama):
        hits = match_vedic_context(q,previous=previous,before=before,after=after)
        if hits:
            return ParadigmCell(q,'padapatha',hits)
    options = derive_vedic_clause(q,before=before,after=after,
                                  previous_finite=previous_finite,syntax=syntax)
    return ParadigmCell(q,'inferred' if options else 'unsupported',options)
