"""Exercise all three modeled Leṭ systems with automatic word accent enabled."""
from collections import Counter
from dataclasses import replace
import json
from pathlib import Path
import sys

from sanskrit_engine import LexicalTinanta,RootRef,let_paradigm,derive_at_verse
from sanskrit_engine.gana_045 import profiles,sounds,P,A
from sanskrit_engine.history_041 import replay
from sanskrit_engine.derivation_coordinator import State
from sanskrit_engine.lexical_native_042 import PE,NU
from sanskrit_engine.phonology import render
from sanskrit_engine.rigveda_047 import index


def strip(word):
    return word.replace('॑','').replace('॒','')


def check(out):
    counts = Counter()
    for c,p in profiles().items():
        q = LexicalTinanta(RootRef(c),'Let',PE[0],NU[0],None,chandasi=True,svaras=True)
        grid = let_paradigm(q)
        counts['roots_attempted']+=1
        counts['roots_with_output']+=any(grid.values())
        if len(grid)!=54:
            raise ValueError(c)
        for (v,system,person,number),variants in grid.items():
            counts['requests']+=1
            counts['completed_cells']+=bool(variants)
            counts['modeled_forms']+=len(variants)
            plain = set()
            for d in variants:
                if not d.completed or d.steps[-1].phase!='vedic-accent':
                    raise ValueError((q,system,d))
                state = State(sounds(p.base))
                for patch in d.history:
                    state = replay(state,patch)
                if (state.tones!=d.steps[-1].after or not state.tones or
                        render(state.base,'devanagari')!=strip(d.output)):
                    raise ValueError((c,system,person,number,d.output))
                plain.add(strip(d.output))
            i = PE.index(person)*3+NU.index(number)
            for r in index().get((c,'p' if v==P else 'a','Let',i),()):
                if r.system!=system:
                    continue
                request = replace(q,pada=v,person=person,number=number,let_stem=system)
                word = derive_at_verse(request,r.verse,token=r.token)
                if not word.completed or strip(word.output) not in plain:
                    raise ValueError((request,r))
                counts['indexed_segmental_matches']+=1
    if counts['indexed_segmental_matches']!=sum(len(rs) for k,rs in index().items() if k[2]=='Let'):
        raise ValueError('incomplete Leṭ validation')
    out.write_text(json.dumps(counts,indent=2,sort_keys=True)+'\n',encoding='utf8')


if __name__=='__main__':
    check(Path(sys.argv[1]))
