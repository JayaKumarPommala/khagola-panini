const fs=require('node:fs'),path=require('node:path')
const root=__dirname,src=path.join(root,'source')
process.chdir(src)
const {parse,cemit}=require(path.join(src,'compiler/parse-only.cjs'))
const ir=parse(false)
const safe=new Set(['get','const','eq','ne','gt','ge','lt','le','and','or','xor','not'])
const effects={}
for(const [name,p] of ir.procs) {
 const read=new Set(),write=new Set(),barrier=new Set()
 for(const i of p.code) {
  if(i.op==='get')read.add(i.arg)
  else if(i.op==='set')write.add(i.arg)
  else if(i.op==='call') {
   let c=effects[i.arg];for(let x of c.read)read.add(x)
   for(let x of c.write)write.add(x);for(let x of c.barrier)barrier.add(x)
  } else if(!safe.has(i.op))barrier.add(i.op)
 }
 effects[name]={kind:p.kind,read:[...read].sort(),write:[...write].sort(),barrier:[...barrier].sort()}
}
fs.writeFileSync(path.join(root,'effects.json'),JSON.stringify(effects,null,2)+'\n')
const names=['frog','lion','monkey','contains','both_affected','reconciles','opposes']
let original=cemit(ir),cached=original
let prefix=`#include <stdint.h>
static _Thread_local uint64_t kh_hits[7],kh_misses[7];
void kh_cache_reset(void) { for(int i=0;i<7;i++) kh_hits[i]=kh_misses[i]=0; }
void kh_cache_counts(uint64_t *h,uint64_t *m) { for(int i=0;i<7;i++){h[i]=kh_hits[i];m[i]=kh_misses[i];} }
#ifdef KH_COUNT
#define HIT(i) (++kh_hits[i])
#define MISS(i) (++kh_misses[i])
#else
#define HIT(i) ((void)0)
#define MISS(i) ((void)0)
#endif
`
for(let k=0;k<names.length;k++) {
 let name=names[k],e=effects[name]
 if(e.kind!=='neuron'||e.write.length||e.barrier.length)throw Error('Unsafe '+name)
 let indices=e.read.map(x=>ir.cells.get(x)), re=new RegExp('static inline I f_'+name+'\\(State \\*v\\) \\{[\\s\\S]*?\\n\\}')
 if(!indices.length)throw Error('Empty read set')
 let match=cached.match(re);if(!match)throw Error('Missing '+name)
 let raw=match[0].replace('f_'+name+'(','raw_'+name+'(')
 let wrapper=`static inline I f_${name}(State *v) {
    static _Thread_local struct { int valid; I vals[${indices.length}]; I result; } cache;
    static const unsigned idx[${indices.length}]={${indices.join(',')}};
    int same=cache.valid;
    for(unsigned j=0;same && j<${indices.length};j++) if(cache.vals[j]!=v->x[idx[j]]) same=0;
    if(same) { HIT(${k}); return cache.result; }
    I result=raw_${name}(v);
    for(unsigned j=0;j<${indices.length};j++) cache.vals[j]=v->x[idx[j]];
    cache.result=result;cache.valid=1; MISS(${k});return result;
}`
 cached=cached.replace(re,()=>raw+'\n'+wrapper)
}
for(let [name,code] of [['original',original],['cached',prefix+cached]]) {
 let dest=path.join(root,'build',name)
 fs.mkdirSync(path.join(dest,'generated'),{recursive:true})
 fs.cpSync(path.join(src,'runtime'),path.join(dest,'runtime'),{recursive:true})
 fs.writeFileSync(path.join(dest,'generated/kernel.inc'),code)
}
console.log('Generated source-order-preserving cache experiment for',names.join(', '))
