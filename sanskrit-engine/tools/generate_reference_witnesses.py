"""Regenerate the reference mapping from Vidyut's pinned release data.

Run from sanskrit-engine with PYTHONPATH=. and vidyut==0.4.0 installed.
Pass the directory with source dhatupatha.tsv and sutrapatha.tsv, then
a destination directory. The survey is deliberately broader than
independently authenticated Sanskrit examples. Only reproducible traces
with matching sūtra text are admitted.
"""
import csv, json, time, hashlib, sys
from pathlib import Path
from vidyut import prakriya as p
from vidyut.lipi import Scheme,transliterate
from sanskrit_engine.catalogue import load
from sanskrit_engine.coverage_map import HANDLERS
from sanskrit_engine.reference_backend import _normalized,_argument,ReferenceEngine,BACKEND_VERSION,_backend
from sanskrit_engine.tripadi import rule_key
if len(sys.argv) != 3:
    raise SystemExit("usage: generate_reference_witnesses.py SOURCE_DIR DEST_DIR")
dp=Path(sys.argv[1]); op=Path(sys.argv[2]); op.mkdir(parents=True,exist_ok=True)
_backend()
for filename, expected in {
    'dhatupatha.tsv': 'bb2013ead0ea536dc7f887164c385c703cb0014ccf6e5af35b87e6d3049ba380',
    'sutrapatha.tsv': 'f2ff798707e8b8ea20dd5cf20a7bbcc4b849f0ab4d726a0a4af890ef87b7e87c',
}.items():
    if hashlib.sha256((dp/filename).read_bytes()).hexdigest()!=expected:
        raise ValueError('pinned source checksum mismatch: '+filename)
v=dict((k,z) for k,z in csv.reader((dp/'sutrapatha.tsv').open(),delimiter='\t') if k!='code')
cat={s.id:s.text for s in load()}
same={k for k,text in cat.items() if k in v and _normalized(transliterate(text,Scheme.Devanagari,Scheme.Slp1))==_normalized(v[k])}
ids=sorted(same,key=rule_key)
bits={rid:1<<i for i,rid in enumerate(ids)}
ds=p.Data(str(dp)).load_dhatu_entries()
a=p.Vyakarana(log_steps=True, is_chandasi=False, use_svaras=False, nlp_mode=False)
candidates={}; seen=set(); changed_seen=set(); unmatched=set()
n=empty=0; t=time.monotonic()
def consider(req):
 global n,empty
 n+=1
 ps=a.derive(_argument(p,req))
 if not ps: empty+=1; return
 present=set(); change=set()
 for pr in ps:
  prev=None
  for s in pr.history:
   result=tuple(s.result)
   if s.source==p.Source.Ashtadhyayi:
    if s.code in same:
     present.add(s.code)
     if prev is not None and prev!=result: change.add(s.code)
    else: unmatched.add(s.code)
   prev=result
 if present:
  x=sum(bits[r] for r in present)
  y=sum(bits[r] for r in change)
  # Deduplicate equivalent coverage sets, keep first request.
  candidates.setdefault((x,y),req)
  seen.update(present); changed_seen.update(change)
def progress(phase):
 print(phase,'requests',n,'rules',len(seen),'new',len(seen-set(HANDLERS)),
       'changed new',len(changed_seen-set(HANDLERS)),'candidates',len(candidates),'sec',round(time.monotonic()-t,2),flush=True)
def root(d):
 x=d.dhatu
 return {'root': x.aupadeshika,'gana':x.gana.name,'root_id':d.code,**({'antargana':x.antargana.name} if x.antargana else {})}
# Explicit stem/gender pairs (not a Cartesian product over genders).
groups={
 'Pum':'rAma deva nara hari guru pitf go rAjan Atman Svan yuvan mahat saKi pati agni vAyu Soma sUrya Bagavat vidvas asmat yuzmat tad etad idam adas kim sarva viSva anya eka dvi tri catur paYcan zaw saptan azwan navan daSan kati prAc arvan anaquh suhfD',
 'Stri':'nadI latA ramA sItA mAtf go div nO strI vaDU vAc dik dfS ap rE svasf duhitf kumArI yuvati dhenU BUmi SrI',
 'Napumsaka':'vAri maDu nAman karman brahman sakTi akzi asTi hfd payas manas cakzus Danus jAnu uras yaSas tejas aSru Siras saras vasu phala tad etad idam adas kim'}
# SLP1 corrections in the explicit stem list.
corrections={'dhenU':'Denu','BUmi':'BUmi','phala':'Pala','suhfD':'suhfd'}
stems=[]
for l,words in groups.items():
 for stem in words.split():
  stem=corrections.get(stem,stem)
  nyap= l=='Stri' and stem in {'nadI','latA','ramA','sItA','kumArI'}
  stems.append((stem,l,nyap))
  for vi in p.Vibhakti.choices():
   for va in p.Vacana.choices():
    req={'kind':'subanta','stem':stem,'linga':l,'vibhakti':vi.name,'vacana':va.name}
    if nyap: req['nyap']=True
    consider(req)
progress('nominal')
for lak in [p.Lakara.Lat,p.Lakara.Lit,p.Lakara.Lun,p.Lakara.Lrt,p.Lakara.Lot,p.Lakara.Lan,p.Lakara.AshirLin,p.Lakara.VidhiLin,p.Lakara.Lut,p.Lakara.Lrn]:
 for d in ds:
  r=root(d)
  # Active grammatical probes; full licensing of roots and constructions
  # remains a separate linguistic question.
  pr=p.Prayoga.Kartari
  for va,pu in [(p.Vacana.Eka,p.Purusha.Prathama),(p.Vacana.Bahu,p.Purusha.Prathama),(p.Vacana.Eka,p.Purusha.Uttama),(p.Vacana.Dvi,p.Purusha.Madhyama)]:
   req={'kind':'tinanta',**r,'prayoga':pr.name,'lakara':lak.name,'purusha':pu.name,'vacana':va.name}
   consider(req)
 progress(lak.name)
for krt in [p.Krt.kta,p.Krt.ktavatu,p.Krt.ktvA,p.Krt.tumun,p.Krt.Rvul,p.Krt.tfc,p.Krt.Satf,p.Krt.SAnac,p.Krt.GaY,p.Krt.kvip,p.Krt.lyuw,p.Krt.kyap,p.Krt.Ryat,p.Krt.yat,p.Krt.tavya,p.Krt.anIyar,p.Krt.ktin,p.Krt.ap,p.Krt.ka,p.Krt.kap,p.Krt.ac,p.Krt.aR,p.Krt.Rini,p.Krt.kmarac,p.Krt.kvarap,p.Krt.kvanip]:
 for d in ds:
  req={'kind':'krdanta',**root(d),'krt':krt.name}
  consider(req)
 progress(krt.name)
# Curated classical stems, but affix eligibility and meaning are computational
# probes, not a claim that every returned form is independently attested.
other='go aSva aja avi hastin nadI gaNgA yamunA himavat takzaSilA pAwaliputra kurukzetra kuru paYcAla magadha kosala gandhAra kASi videha matsya kaSyaPa garga vatsa gotama agastya atri aSvapati manu Bharata BrAtf agni indra soma rudra vizRu Aditya Siva vAyu sUrya deva rAjan rAma Kaqga sinDu mAtf pitf BrAtf dugDa daDi madhu maDu guqa tila yava vrIhi SAlI vrIhi odana anna vrIhi lavaRa Sata sahasra daSa dvi tri catur paYca eka sarva bahu alpa vfdDa laghu guru SUra Suci Sva Sabda nIla Sukla kfzRa mahat dfQa nara manuza manuSya grAma nagara jana deSa samudra parvata vana pAda hasta aNga danta Siras karRa mukha guRa sukha duHKa priya satya Dana yuga kAla rAtri divasa mAsa varza vasanta grIzma hemanta vAsa yajYa veda vyAkaraRa vyAkaraRa pada sUtra kavya kAvya brAhmaRa rAjanya SUdra jAti putra kumAra BrAtf Sakti bala manas tejas Sreyas Sreyas aSman loha suvarRa rajata kAzWa kUpa udaka vastra paTa atithi kumbha kaTa yajvan devadatta'.split()
for stem in dict.fromkeys([s for s,_,_ in stems]+other):
 try: p.Pratipadika.basic(stem)
 except ValueError: continue
 for td in p.Taddhita.choices():
  req={'kind':'taddhitanta','stem':stem,'taddhita':td.name}
  # Skip anything that cannot be represented by our public input schema.
  try: _argument(p,req)
  except ValueError: continue
  consider(req)
progress('taddhita')
# Secondary formations derived from a representative subset of the roots.
selected=[d for d in ds if d.dhatu.aupadeshika in {'BU','as','qukfY','qukfY','gamx~','gami~','kf','pac','paWa~','paW','vid','jYA','dA','qudAY','DA','quDA Y','nIY','nI','ji','qupa~ca~z','han','ha\u006e','Sru','zWA','iR','iN','Rud','yaj','vaci~','vac','dfS','dfSi~r','janI~','janu~','yuj','yujir','BU','lip','liKa~'}]
selected += ds[::12]
for d in selected:
 for suffix in (p.Sanadi.Ric,p.Sanadi.san,p.Sanadi.yaN,p.Sanadi.yaNluk):
  for lak in (p.Lakara.Lat,p.Lakara.Lun,p.Lakara.Lit):
   req={'kind':'tinanta',**root(d),'sanadi':[suffix.name],'prayoga':'Kartari','lakara':lak.name,'purusha':'Prathama','vacana':'Eka'}
   consider(req)
 for prefix in ('pra','sam','anu','upa','ni','vi','A','ud','pari','nis','dur','aBi'):
  for lak in (p.Lakara.Lat,p.Lakara.Lun):
   req={'kind':'tinanta',**root(d),'prefixes':[prefix],'prayoga':'Kartari','lakara':lak.name,'purusha':'Prathama','vacana':'Eka'}
   consider(req)
progress('secondary')
print('unmatched source-text observed IDs',len(unmatched),flush=True)
# Greedy cover of pairs: every reported ID must have a witness, and if any
# term-changing witness was seen for that ID, select one of those.
remaining=sum(bits[r] for r in seen)
remaining_change=sum(bits[r] for r in changed_seen)
selected=[]
while remaining or remaining_change:
 best=max(candidates,key=lambda z: ((z[0]&remaining).bit_count()+2*(z[1]&remaining_change).bit_count(),(z[1]&remaining_change).bit_count()))
 assert (best[0]&remaining) or (best[1]&remaining_change)
 selected.append(candidates.pop(best))
 remaining &= ~best[0]; remaining_change &= ~best[1]
print('selected',len(selected),flush=True)
# Re-run through actual public entry point, create a witness on a concrete
# branch and step, prefer term-changing observed rules over unchanged steps.
e=ReferenceEngine(); cases={}; rules={}
for i,req in enumerate(selected):
 case=f'R{i+1:04}'
 cases[case]=req
 for pr in e.derive(req):
  branch_sha=pr.fingerprint
  for j,s in enumerate(pr.steps):
   if s.source!='Ashtadhyayi' or s.rule not in same: continue
   changed= j>0 and s.terms!=pr.steps[j-1].terms
   kind='changed_terms' if changed else 'unchanged_or_initial_terms'
   if s.rule not in rules or (changed and rules[s.rule]['event_kind']!=kind):
    rules[s.rule]={'rule_id':s.rule,'case_id':case,'branch_sha256':branch_sha,'step_index':j,
                   'output_slp1':pr.text,'event_kind':kind,'source_slp1':v[s.rule]}
replay_missing = seen - rules.keys()
changed_replay = {k for k,r in rules.items() if r['event_kind']=='changed_terms'}
print('survey-only IDs excluded',sorted(replay_missing),flush=True)
print('term-change observations not reproduced as such',sorted(changed_seen-changed_replay),flush=True)
if len(set(rules)-set(HANDLERS)) < 500:
    raise ValueError('fewer than 500 new reference-witnessed IDs')
# Drop requests no longer referenced after replacing designation witnesses.
cases={k:v for k,v in cases.items() if k in {r['case_id'] for r in rules.values()}}
(op/'reference_witnesses.json').write_text(json.dumps({'backend_version':BACKEND_VERSION,
 'source_tag':'py-0.4.0','dhatupatha_sha256':hashlib.sha256((dp/'dhatupatha.tsv').read_bytes()).hexdigest(),
 'sutrapatha_sha256':hashlib.sha256((dp/'sutrapatha.tsv').read_bytes()).hexdigest(),
 'survey_requests':n,'survey_only_ids':sorted(replay_missing,key=rule_key),'survey_empty_requests':empty,'unmatched_observed_ids':sorted(unmatched,key=lambda x:tuple(int(y) for y in x.split('.')) if all(y.isdigit() for y in x.split('.')) else (99,)),
 'cases':cases},indent=2,ensure_ascii=False)+'\n')
with (op/'reference_rules.tsv').open('w',encoding='utf-8',newline='') as f:
 w=csv.DictWriter(f,fieldnames=list(next(iter(rules.values()))),delimiter='\t',lineterminator='\n'); w.writeheader()
 w.writerows(rules[key] for key in sorted(rules,key=rule_key))
print('final',len(cases),len(rules),len(set(rules)-set(HANDLERS)),len(changed_replay-set(HANDLERS)),n,empty,round(time.monotonic()-t,2),flush=True)
