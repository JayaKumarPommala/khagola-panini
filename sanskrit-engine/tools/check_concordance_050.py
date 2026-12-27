"""Replay context retrieval for the expanded index, separate from blind scoring."""
from collections import Counter
import json
from pathlib import Path
import sys
from audit_accent_050 import align
from sanskrit_engine import (LexicalTinanta,RootRef,derive_at_verse,
                             match_vedic_context,gana_profile)
from sanskrit_engine.gana_045 import P,A,sounds
from sanskrit_engine.lexical_native_042 import PE,NU
from sanskrit_engine.rigveda_047 import index
from sanskrit_engine.history_041 import replay
from sanskrit_engine.derivation_coordinator import State


def check(padas,verbs,annotations,out):
    contexts,passages = align(padas,verbs,annotations)
    counts = Counter()
    tokens = set()
    for (c,v,la,i),rows in index().items():
        for r in rows:
            counts['indexed_readings'] += 1
            tokens.add(r.token)
            key = (r.verse,r.token)
            if contexts.get(key) is None:
                counts['unaligned'] += 1
                continue
            q = LexicalTinanta(RootRef(c),la,PE[i//3],NU[i%3],P if v=='p' else A,
                               chandasi=True,svaras=True,let_stem=r.system if la=='Let' else None)
            previous,left,right = passages[key]
            group = match_vedic_context(q,previous=previous,before=left,after=right)
            if not group:
                counts['ambiguous_or_missing'] += 1
                continue
            expected = derive_at_verse(q,r.verse,token=r.token)
            if expected not in group or any(d.output!=expected.output for d in group):
                raise ValueError((q,r))
            state = State(sounds(gana_profile(c).base))
            for event in expected.history:
                state = replay(state,event)
            if not state.tones or state.tones!=expected.steps[-1].after:
                raise ValueError((q,r,'tone replay'))
            counts['matched_readings'] += 1
            counts['multiple_agreeing_witnesses'] += len(group)>1
    counts['distinct_tokens'] = len(tokens)
    print(counts)
    out.write_text(json.dumps(counts,indent=2,sort_keys=True)+'\n',encoding='utf8')


if __name__=='__main__':
    check(*map(Path,sys.argv[1:]))
