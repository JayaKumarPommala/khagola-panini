import ctypes as c,random,json
I=c.c_int64; A=I*32; O=I*128
libs=[c.CDLL('/tmp/order-'+s+'.so') for s in ['original','counted']]
for lib in libs: lib.kh_eval.argtypes=[c.POINTER(I),c.POINTER(I)]
counted=libs[1]
counted.kh_cache_counts.argtypes=[c.POINTER(c.c_uint64),c.POINTER(c.c_uint64)]
names=['frog','lion','monkey','contains','both_affected','reconciles','opposes']
def request(moon,elapsed=5000,chart=True):
 v=[0]*32;v[0]=moon;v[1]=10000;v[2]=elapsed;v[3]=100
 v[9]=4;v[10]=1 if chart else 0
 for k in range(11,27,2):v[k]=(k*12345)%3600000;v[k+1]=10000
 return v
def check(v):
 results=[]
 for lib in libs:
  out=O();status=lib.kh_eval(A(*v),out);results.append((status,bytes(out)))
 assert results[0]==results[1]
 return results[0][0]
r=random.Random(827)
result={}
for label,seq in [
 ('repeat',[300000]*1000),
 ('adjacent_29_90_to_30_10',[299000+(i%21)*100 for i in range(2100)]),
 ('random',[r.randrange(3600000) for _ in range(5000)])]:
 counted.kh_cache_reset()
 for m in seq:assert check(request(m))==0
 h=(c.c_uint64*7)();miss=(c.c_uint64*7)();counted.kh_cache_counts(h,miss)
 result[label]={name:{'hits':h[i],'misses':miss[i]} for i,name in enumerate(names)}
print(json.dumps(result,indent=2))
