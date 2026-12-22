import json,pathlib
R=pathlib.Path(__file__).resolve().parent
data=json.loads((R/'ordering.json').read_text())
def interval(mask,n):
 ids=[i for i in range(n) if mask>>i&1]
 return (ids[0],ids[-1]) if ids and len(ids)==ids[-1]-ids[0]+1 else None
lines=['#include <stdint.h>','#include <stdbool.h>']
spec=[]
for domain,d in data.items():
 n=d['N']; order=d['order_position_to_canonical_id']; inv=[order.index(i) for i in range(n)]
 lines.append('static const uint8_t rank_'+domain+'['+str(n)+']={'+','.join(map(str,inv))+'};')
 for j,c in enumerate(d['classes']):
  mask=c['mask']; opt=c['optimized_mask']; a=interval(mask,n); b=interval(opt,n)
  base=f'((UINT32_C({mask}) >> x) & 1u)'
  if a: base=f'((uint32_t)(x - {a[0]}u) <= {a[1]-a[0]}u)'
  alt=f'((UINT32_C({opt}) >> y) & 1u)'
  if b: alt=f'((uint32_t)(y - {b[0]}u) <= {b[1]-b[0]}u)'
  lines.append(f'static inline unsigned canonical_{domain}_{j}(uint32_t x) {{ return x<{n}u && {base}; }}')
  lines.append(f'static inline unsigned reordered_{domain}_{j}(uint32_t x) {{ if(x>={n}u)return 0; uint32_t y=rank_{domain}[x]; return {alt}; }}')
  spec.append({'domain':domain,'j':j,'n':n,'mask':mask,'optimized_mask':opt,'rank':inv,'canonical_interval':a,'optimized_interval':b})
lines.append('')
(R/'generated.h').write_text('\n'.join(lines))
(R/'codegen.json').write_text(json.dumps(spec))
c=['#include "generated.h"','#include <stdio.h>','#include <limits.h>','int main(void) { unsigned checks=0;']
for s in spec:
 d,j,n,m=[s[k] for k in ('domain','j','n','mask')]
 c.append(f'for(uint32_t x=0;x<66;x++) {{ unsigned e=x<{n}u && ((UINT32_C({m})>> (x&31))&1u); if(canonical_{d}_{j}(x)!=e || reordered_{d}_{j}(x)!=e)return 1; checks++; }}')
 c.append(f'if(canonical_{d}_{j}(UINT32_MAX) || reordered_{d}_{j}(UINT32_MAX))return 1;')
c.append('printf("PASS %u C membership checks\\n",checks);return 0;}')
(R/'check_generated.c').write_text('\n'.join(c)+'\n')
print('Generated',len(spec),'class implementations')
