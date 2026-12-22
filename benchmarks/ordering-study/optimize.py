"""Exact weighted linear ordering for small, explicitly separated universes."""
import json,itertools,pathlib,random
ROOT=pathlib.Path(__file__).resolve().parent
SRC=ROOT/'source/src'
# Canonical IDs are retained. Classes below are equal-weight samples.
graha=[('positive_base',48,'kalachakra:421'),('negative_base',453,'kalachakra:421'),
 ('moon',2,'kalachakra:423'),('mercury',8,'kalachakra:432'),
 ('all',511,'kalachakra:439'),('anchor_filter',197,'kalachakra:500'),
 ('anchor_subset',56,'08_rules:26'),('tag_filter',461,'08_rules:48'),
 ('contact_filter',495,'07_yogas:64'),('node_mask',384,'08_rules:275'),
 ('classical',127,'kalachakra:515')]
houses=[('kendra',585,'09_vectors:127'),('trikona',273,'09_vectors:127'),
 ('growth_challenge',1060,'09_vectors:128'),('dusthana',2208,'09_vectors:128'),
 ('union',857,'09_vectors:130'),('non_lagna_kendra',584,'09_vectors:132'),
 ('non_lagna_trikona',272,'09_vectors:132'),('annual_support',985,'09_rings:76'),
 ('eighth',128,'09_vectors:129')]
# Absolute sign sets induced by the source's sign-modulo and relative-house operations.
signs=[('modality_'+str(i),sum(1<<s for s in range(12) if s%3==i),'09_static:119-120') for i in range(3)]
for name,mask,loc in houses[:4]:
 for anchor in range(12):
  signs.append((name+'_anchor_'+str(anchor),((mask<<anchor)|(mask>>(12-anchor)))&4095,loc+' rotated by anchor'))
def unique(rows):
 d={}
 for name,m,loc in rows:
  if m in d: d[m]['aliases'].append(name)
  else: d[m]={'mask':m,'name':name,'aliases':[],'source':loc,'weight':1}
 return list(d.values())
def runs(mask,order):
 bits=[(mask>>i)&1 for i in order]
 return sum(b and (j==0 or not bits[j-1]) for j,b in enumerate(bits))
def score(rows,order):
 return sum(r['weight']*runs(r['mask'],order) for r in rows)
def solve(n,rows):
 # Cost is twice the weighted run count, including both zero sentinels.
 sig=[sum(1<<k for k,r in enumerate(rows) if r['mask']>>i&1) for i in range(n)]
 def weight(bits):
  z=0
  while bits:
   low=bits&-bits; z+=rows[low.bit_length()-1]['weight']; bits-=low
  return z
 edge=[[weight(a^b) for b in sig] for a in sig]
 end=[weight(a) for a in sig]
 full=(1<<n)-1
 dp=[[10**9]*n for _ in range(1<<n)]
 prev=[[-1]*n for _ in range(1<<n)]
 for i in range(n): dp[1<<i][i]=end[i]
 for subset in range(1,full+1):
  for last in range(n):
   if not subset>>last&1: continue
   old=subset^(1<<last)
   if not old: continue
   for p in range(n):
    if old>>p&1:
     v=dp[old][p]+edge[p][last]
     if v<dp[subset][last]: dp[subset][last]=v;prev[subset][last]=p
 last=min(range(n),key=lambda i:dp[full][i]+end[i])
 optimum=dp[full][last]+end[last]
 order=[]; subset=full
 while last!=-1:
  order.append(last); p=prev[subset][last]; subset^=1<<last;last=p
 order.reverse()
 assert optimum==2*score(rows,order)
 return order,optimum//2
def test():
 r=random.Random(23)
 for n in range(2,8):
  rows=[{'mask':r.randrange(1,1<<n),'weight':r.randrange(1,4)} for _ in range(8)]
  _,v=solve(n,rows)
  assert v==min(score(rows,p) for p in itertools.permutations(range(n)))
def main():
 test()
 output={}
 for name,n,data in [('graha',9,graha),('house',12,houses),('sign',12,signs)]:
  rows=unique(data); order,opt=solve(n,rows)
  baseline=score(rows,range(n)); lower=sum(r['weight'] for r in rows if r['mask'])
  for r in rows:
   r['canonical_runs']=runs(r['mask'],range(n))
   r['optimized_runs']=runs(r['mask'],order)
   r['optimized_mask']=sum(((r['mask']>>old)&1)<<new for new,old in enumerate(order))
  output[name]={'N':n,'order_position_to_canonical_id':order,'canonical_runs':baseline,
    'optimal_runs':opt,'C1P':opt==lower,'C1P_lower_bound':lower,'classes':rows}
  print(name,'classes',len(rows),'runs',baseline,'->',opt,'C1P',opt==lower,'order',order)
 (ROOT/'ordering.json').write_text(json.dumps(output,indent=2)+'\n')
if __name__=='__main__': main()
