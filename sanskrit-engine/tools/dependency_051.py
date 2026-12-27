"""Optional unaccented DCS dependency input for clause segmentation."""
from dataclasses import replace
import re


def dependencies(path):
    """Read the parsed hymns or a six-column, tone-free projection."""
    if path.is_file():
        with path.open(encoding='utf8') as f:
            return {t:(pos,rel,head,lemma,case) for t,pos,rel,head,lemma,case in
                    (line.rstrip('\n').split('\t') for line in f)}
    data = {}
    for file in sorted(path.glob('*.conllu_parsed')):
        for sent in file.read_text(encoding='utf8').split('\n\n'):
            rows = [x for line in sent.splitlines()
                    if len(x:=line.split('\t'))==10 and x[0].isdigit()]
            tokens = {}
            for x in rows:
                m = re.search(r'OccId=(\d+)',x[9])
                if m:
                    tokens[x[0]] = m[1]
            for x in rows:
                if x[0] in tokens:
                    case = re.search(r'Case=([^|]+)',x[5])
                    data[tokens[x[0]]] = (x[3],x[7],tokens.get(x[6],'0'),x[2],
                                          case[1] if case else '-')
    if not data:
        raise ValueError('no parsed hymns')
    return data


SUBORDINATE = {'acl','advcl','acl:rel','csubj','advcl:temp','advcl:cond'}


def refine(syntax,prev,row,i,position,finite,agents,ud):
    ids = row[7].split()
    t = ids[i]
    if not i or t not in ud or not position:
        return syntax
    def attr(k,j):
        return ud.get(k,('-',)*5)[j]
    def verb(k):
        return (k in finite and k not in agents and attr(k,0) in ('VERB','AUX')
                and finite[k] not in ('ā','ava'))
    words = row[4].split()
    back = prev[7].split() if prev and prev[:3]==row[:3] else []
    b = ids[:i]
    rel,head = ud[t][1:3]
    left = words[:position]
    # An intervening vocative is outside the predication. Also recognize
    # parallel verb + nominal | verb + ... where the first nominal has
    # no dependency on the second predicate.
    voc = syntax.vocatives
    edge = bool(voc and i>voc and verb(b[-voc-1]))
    free = all(attr(k,2)!=t for k in b)
    if free and i==position==2 and verb(b[0]) and attr(b[-1],0) in ('NOUN','ADJ','PRON'):
        edge = True
    if (free and attr(b[-1],2) in b and verb(attr(b[-1],2))
            and attr(b[-1],1) in ('obj','obl','iobj') and i==position
            and attr(b[-1],0)=='NOUN' and not any(attr(k,4)=='Voc' for k in b)):
        edge = True
    # A relative or temporal predicate may be coordinated across pādas.
    subordinate = ((rel in SUBORDINATE and 'na' not in left
                    and left[-1] not in ('vi','te') and not syntax.preceding_gati)
                   or (rel=='conj' and head in back and attr(head,1) in SUBORDINATE))
    # Retain dependency across a metrical break if the verb depends
    # on the previous pāda's relative construction. A sentence conjunct
    # and a demonstrative restart must not inherit the dependency.
    if (head in back and rel in ('conj','ccomp','acl','advcl')
            and any(attr(k,3)=='yad' for k in back) and 'na' not in left
            and not (rel=='conj' and any(attr(k,3)=='uta' for k in back))):
        subordinate = True
    # Kāśikā 8.1.65 distinguishes paired eka/anya from numeral eka.
    paired = (not syntax.prior_finite and any(attr(k,3) in ('eka','anya') for k in b)
              and any(attr(k,3) in ('eka','anya') for k in ids[i+1:]))
    # Parallel predicates with their own complements.
    verbs = [k for k in b if verb(k)]
    repeated = bool(verbs and attr(verbs[0],3)==attr(t,3)!='-' and 'uta' not in left
                    and attr(b[-1],2) in verbs)
    # Contrasted case forms in parallel openings with a final vocative.
    contrast = bool(back and position==1 and len(words)==3 and attr(ids[-1],4)=='Voc'
                    and attr(back[0],3)==attr(b[0],3)!='-' and attr(back[0],4)!=attr(b[0],4))
    return replace(syntax,clause_start=edge,subordinate=subordinate,
                   contrast=contrast or repeated,paired_indefinites=paired)
