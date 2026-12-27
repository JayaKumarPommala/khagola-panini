"""Check kartari and replay each modeled yak derivation in the other prayogas."""
from collections import Counter
from dataclasses import replace
from pathlib import Path
import json
import sys
from tempfile import TemporaryDirectory
from check_let_049 import check as kartari, strip
from sanskrit_engine import (LexicalTinanta, RootRef, let_paradigm, derive_prakriya,
                             plan_tense)
from sanskrit_engine.gana_045 import A, profiles, karma, sounds
from sanskrit_engine.derivation_coordinator import State
from sanskrit_engine.history_041 import replay
from sanskrit_engine.phonology import render


def check(out):
    with TemporaryDirectory() as d:
        path = Path(d)/'agent.json'
        kartari(path)
        counts = {'Kartari':json.loads(path.read_text(encoding='utf8')),
                  'Karmani':Counter(),'Bhave':Counter()}
    for code,p in profiles().items():
        if ('k','Lat') not in p.licenses:
            continue
        kind = karma(code)
        if kind not in ('sakarmaka','dvikarmaka','akarmaka'):
            raise ValueError(code)
        mode = 'Bhave' if kind=='akarmaka' else 'Karmani'
        tally = counts[mode]
        q = LexicalTinanta(RootRef(code),'Let','Prathama','Eka',None,prayoga=mode,
                           chandasi=True,svaras=True)
        grid = let_paradigm(q)
        if len(grid)!=(3 if mode=='Bhave' else 27):
            raise ValueError(code)
        tally['roots'] += 1
        for (pada,system,person,number),variants in grid.items():
            if pada!=A or bool(variants)!=(system=='Lat'):
                raise ValueError((code,system))
            tally['requests'] += 1
            if not variants:
                continue
            req = replace(q,let_stem=system,pada=A,person=person,number=number,svaras=False)
            d = derive_prakriya(req)
            if plan_tense(req).status!='planned' or d.output!=render_word(variants[0]):
                raise ValueError((req,d.output))
            tally['completed_cells'] += 1
            for result in variants:
                state = State(sounds(p.base))
                for step in result.history:
                    state = replay(state,step)
                if (not result.completed or state.tones!=result.steps[-1].after or
                        not state.tones or render(state.base,'devanagari')!=strip(result.output)):
                    raise ValueError(req)
                tally['modeled_forms'] += 1
    out.write_text(json.dumps(counts,indent=2,sort_keys=True)+'\n',encoding='utf8')


def render_word(result):
    from sanskrit_engine.phonology import parse
    return render(parse(strip(result.output),'devanagari'))


if __name__=='__main__':
    check(Path(sys.argv[1]))
