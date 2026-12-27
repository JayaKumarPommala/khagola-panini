"""Verify each new lexical anchor and replay all additions against Run 20."""
from collections import Counter, defaultdict
from pathlib import Path
import csv
import json
import sys

from check_sources_046 import ROOT, source_index
from sanskrit_engine import (RootRef, LexicalTinanta, derive_at_verse,
                             derive_prakriya, plan_tense, lakara_paradigm)
from sanskrit_engine.gana_045 import LAS, P, A, profiles, slp, sounds
from sanskrit_engine.lexical_native_042 import PE, NU
from sanskrit_engine.families_051 import links, LEXICAL
from sanskrit_engine.rigveda_047 import index
from sanskrit_engine.history_041 import replay
from sanskrit_engine.derivation_coordinator import State
from sanskrit_engine.phonology import render


def validate(src,out):
    out.mkdir(exist_ok=True,parents=True)
    with (ROOT/'docs/SUPPLEMENT_050.tsv').open(encoding='utf8') as f:
        pending = {r['code']:r for r in csv.DictReader(f,delimiter='\t') if r['open_question']!='-'}
    data = profiles()
    old = profiles(run50=True)
    dp = {r['baseindex']:r for r in json.loads((src/'data.txt').read_text(encoding='utf8'))['data']}
    kv = json.loads((src/'kashika.txt').read_text(encoding='utf8'))
    if 'मोक्षते' not in kv['74057'] or 'मुचो' not in kv['74057']:
        raise ValueError('muc + san exclusion')
    vocab = source_index(src)
    # A headword hit is a candidate, not evidence for the requested
    # sense, class or voice. Keep negative searches reproducible too.
    candidates = defaultdict(list)
    for target,profile in data.items():
        if not profile.supplemental and target in dp:
            candidates[profile.base].append('DP:'+target)
    for key,(lemma,_) in vocab.items():
        candidates[lemma].append(key)
    notes = defaultdict(list)
    for c,base,target,voices,sense in links():
        entry = dp[target]
        if (not entry['artha'].startswith(sense) or data[c].base!=base or
                'DP:'+target not in data[c].flags or c not in pending):
            raise ValueError((c,target))
        notes[c].append('DP:'+target+' '+entry['dhatu']+' '+sense+' '+voices)
    anchors = {
        'VCP:37159':('BlASyate','BlASate','aBlASizwa','baBlASe'),
        'VCP:20755':('jarca(rCa)','ajarcI(rCI)t','jajarcca(rcCa)'),
        'VCP:21638':('aJarcIt','jaJarca'), 'VCP:21639':('aJarCIt','jaJarCa'),
        'VCP:20761':('ajarJIt','jajarJa'), 'VCP:42795':('vrIqyate','avrIqizwa'),
        'VCP:10974':('olaRqati','OlaRqIt','olaRqAm'), 'VCP:44144':('SyAyate','aSyAsta'),
        'SKD:23678':('aplusat',),
    }
    for ref,parts in anchors.items():
        if any(part not in vocab[ref][1] for part in parts):
            raise ValueError(ref)
    for c in pending:
        notes[c].extend(f for f in data[c].flags if f in anchors)
    for c,(_,ref,part) in LEXICAL.items():
        if not notes[c] or ref not in notes[c]:
            raise ValueError(c)
    counts = Counter()
    for (c,v,la,i),rows in index().items():
        if c not in pending:
            continue
        for row in rows:
            q = LexicalTinanta(RootRef(c),la,PE[i//3],NU[i%3],P if v=='p' else A,
                               chandasi=True,svaras=True,let_stem=row.system if la=='Let' else None)
            d = derive_at_verse(q,row.verse,token=row.token)
            if not d.completed or not d.history:
                raise ValueError((q,row))
            notes[c].append('RV:'+row.verse+'#'+row.token)
            counts['rv_readings'] += 1
    def verify(d,p):
        state = State(sounds(p.base))
        for patch in d.history:
            state = replay(state,patch)
        if not d.history or not d.completed or render(state.base)!=d.output:
            raise ValueError((p.code,d.output))
    added = []
    for c,p in data.items():
        if not old[c].licenses.items() <= p.licenses.items():
            raise ValueError(('old license lost',c))
        if p.cited:
            q = LexicalTinanta(RootRef(c),'Lat',PE[0],NU[0],None)
            for cell in lakara_paradigm(q,model_thematic=True).values():
                if cell.source=='thematic-model':
                    verify(cell.derivations[0],p)
                    counts['optional_thematic_cells'] += 1
        new = sorted(p.licenses.keys()-old[c].licenses.keys())
        for v,la in new:
            for i in range(9):
                q = LexicalTinanta(RootRef(c),la,PE[i//3],NU[i%3],P if v=='p' else A)
                d = derive_prakriya(q)
                verify(d,p)
                if plan_tense(q).status!='planned':
                    raise ValueError(q)
                counts['new_cells'] += 1
                if i==0:
                    added.append([c,p.base,v,la,slp(d.output),','.join(p.flags)])
        if new and c not in pending:
            counts['previously_partial'] += 1
            counts['previously_partial_now_full'] += all(p.padas(l) for l in LAS)
    with (out/'PRINCIPAL_051.tsv').open('w',encoding='utf8',newline='') as f:
        w = csv.writer(f,delimiter='\t',lineterminator='\n')
        w.writerow(['code','base','voice','lakara','generated_3sg','profile_flags'])
        w.writerows(added)
    if len(pending)!=81 or not set(notes)<=pending.keys():
        raise ValueError('population drift')
    with (out/'SUPPLEMENT_051.tsv').open('w',encoding='utf8',newline='') as f:
        w = csv.writer(f,delimiter='\t',lineterminator='\n')
        w.writerow('code base source decision anchor categories missing alternate exact_headword_candidates open_question'.split())
        for c,r in pending.items():
            p = data[c]
            missing = [l for l in LAS if not p.padas(l)]
            status = ('ten-categories' if not missing else 'nonpresent' if p.licenses
                      else 'rigvedic' if notes[c] else 'open')
            if bool(notes[c]) != (status!='open'):
                raise ValueError(c)
            counts[status] += 1
            why = r['open_question'] if status=='open' else '-'
            why = {
                '01.2142':'VCP 10948 gives curādi ojayati, no simple bhvādi present',
                '01.2143':'VCP 32876 gives pūjayati, no simple bhvādi present',
                '01.2159':'VCP 42073 fanning has curādi vījayati. FSKD 33585 motion is distinct',
                '01.2313':'VCP 15785 and 15786 do not establish the abstinence sense',
                '01.2435':'VCP 27338 initiation does not establish the requested desiderative of dih',
                '01.2440':'VCP 17331 gaveṣayate has the curādi stem, not gaveṣate',
                '01.2463':'DP 10.0194 senses of showing and biting do not establish destruction',
                '03.2002':'VCP 31419 and 31420 drinking and protecting do not establish rising again',
                '03.2003':'VCP 19697–19699 gathering does not establish the perceptive middle',
                '04.2000':'VCP 24644 and 24645 giving do not establish binding',
                '04.2002':'VCP 21515 aging does not establish overpowering',
                '06.2063':'VCP 24377 active or 24512 curādi middle, neither tudādi middle',
                '07.2001':'DCS 156148 tags ṛñjate singular. Do not reuse the same token for infixed plural',
                '09.2033':'VCP 24381 dāmyati is divādi active. RV 1.174.2 does not license dam Leṭ',
                '10.2043':'VCP 47358 sphaṭati is bhvādi, not the requested curādi',
                '10.2064':'VCP 15589 kruḍati is tudādi. No verified curādi stem',
                '10.2130':'VCP 37774 malate is bhvādi middle, not curādi active',
            }.get(c,why)
            if c=='01.2449':
                why = 'Kāśikā 7.4.57 assigns mokṣate to intransitive muc + san. Independent root unproved'
            w.writerow([c,p.base,p.source,status,' | '.join(notes[c]) or '-',10-len(missing),
                        ','.join(missing) or '-',r['alternate'],','.join(candidates[p.base]) or '-',why])
    print(counts)


if __name__=='__main__':
    validate(*map(Path,sys.argv[1:]))
