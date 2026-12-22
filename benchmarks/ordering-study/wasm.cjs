// Minimal standalone Wasm backend for the generated class predicates.
const fs=require('node:fs'), path=require('node:path')
const spec=JSON.parse(fs.readFileSync(path.join(__dirname,'codegen.json')))
const domains=['graha','house','sign']
const data=JSON.parse(fs.readFileSync(path.join(__dirname,'ordering.json')))
const U=n=>{const a=[]; do {let b=n&127;n>>>=7;a.push(b|(n?128:0))}while(n);return a}
const S=n=>{const a=[];for(;;){let b=n&127;n>>=7;let done=(n===0&&!(b&64))||(n===-1&&(b&64));a.push(b|(done?0:128));if(done)return a}}
const vec=a=>[...U(a.length),...a.flat()]
const str=s=>{let b=[...Buffer.from(s)];return [...U(b.length),...b]}
const sec=(id,b)=>[id,...U(b.length),...b]
const get=i=>[0x20,...U(i)], set=i=>[0x21,...U(i)], con=n=>[0x41,...S(n)]
const load=(offset,byte=false)=>[byte?0x2d:0x28,...U(byte?0:2),...U(offset)]
const funcs=[],expList=[]
function add(name,type,locals,body) {
 const i=funcs.length;funcs.push({type,body:[...locals,...body,0x0b]})
 expList.push([...str(name),0,...U(i)]);return i
}
function pred(mask,range,x) {
 if(range)return [...x,...con(range[0]),0x6b,...con(range[1]-range[0]),0x4d]
 return [...con(mask),...x,0x76,...con(1),0x71]
}
for(const s of spec) {
 let {domain:d,j,n,mask,optimized_mask:m,canonical_interval:a,optimized_interval:b}=s
 add('c_'+d+'_'+j,0,[0],[...get(0),...con(n),0x49,0x04,0x7f,
  ...pred(mask,a,get(0)),0x05,...con(0),0x0b])
 add('r_'+d+'_'+j,0,[1,1,0x7f],[...get(0),...con(n),0x49,0x04,0x7f,
  ...get(0),...load(domains.indexOf(d)*16,true),...set(1),
  ...pred(m,b,get(1)),0x05,...con(0),0x0b])
}
const direct=add('both_direct',1,[0],[...get(0),...con(453),0x71,...con(0),0x47,
 ...get(1),...con(453),0x71,...con(0),0x47,0x71])
const table=add('both_table',2,[1,1,0x7f],[...get(2),...con(4),0x6c,...load(64),...set(3),
 ...get(0),...get(3),0x71,...con(0),0x47,...get(1),...get(3),0x71,...con(0),0x47,0x71])
// Loop within Wasm to amortize JS call overhead.
function bench(name,callee,withId) {
 let idx=[...get(1),...con(1023),0x71,...con(4),0x6c]
 let body=[0x02,0x40,0x03,0x40,...get(1),...get(0),0x4f,0x0d,1,
  ...get(2),...idx,...load(256),...idx,...load(4352)]
 if(withId)body.push(...idx,...load(8448))
 body.push(0x10,...U(callee),0x6a,...set(2),...get(1),...con(1),0x6a,...set(1),
  0x0c,0,0x0b,0x0b,...get(2))
 add(name,0,[1,2,0x7f],body)
}
bench('bench_direct',direct,false);bench('bench_table',table,true)
expList.push([...str('memory'),2,0])
const types=[[0x60,1,0x7f,1,0x7f],[0x60,2,0x7f,0x7f,1,0x7f],[0x60,3,0x7f,0x7f,0x7f,1,0x7f]]
const init=Buffer.alloc(72)
for(let d=0;d<3;d++) {
 let order=data[domains[d]].order_position_to_canonical_id
 for(let i=0;i<order.length;i++)init[d*16+order[i]]=i
}
init.writeUInt32LE(48,64);init.writeUInt32LE(453,68)
const bytes=Buffer.from([0,97,115,109,1,0,0,0,
 ...sec(1,vec(types)),...sec(3,vec(funcs.map(f=>U(f.type)))),
 ...sec(5,[1,0,1]),...sec(7,vec(expList)),
 ...sec(10,vec(funcs.map(f=>[...U(f.body.length),...f.body]))),
 ...sec(11,[1,0,0x41,0,0x0b,...U(init.length),...init])])
fs.writeFileSync(path.join(__dirname,'predicates.wasm'),bytes)
async function main() {
 const {instance}=await WebAssembly.instantiate(bytes);const e=instance.exports
 const mem=new Uint8Array(e.memory.buffer),words=new Uint32Array(e.memory.buffer)
 for(let d=0;d<3;d++){let name=domains[d],o=data[name].order_position_to_canonical_id
  for(let i=0;i<o.length;i++)mem[d*16+o[i]]=i}
 words[64/4]=48;words[68/4]=453
 let checks=0
 for(const s of spec)for(let x=-2;x<=65;x++){
  let expected=x>=0&&x<s.n?(s.mask>>>x)&1:0
  for(let kind of ['c','r'])if(e[kind+'_'+s.domain+'_'+s.j](x)!==expected)throw Error('mismatch '+JSON.stringify(s))
  checks++
 }
 for(let b=0;b<512;b++)for(let s=0;s<512;s++)
  if(e.both_direct(b,s)!==e.both_table(b,s,1))throw Error('both mismatch')
 let seed=12345
 const rnd=()=>{seed=(Math.imul(seed,1664525)+1013904223)>>>0;return seed}
 for(let i=0;i<1024;i++){words[256/4+i]=(rnd()>>>16)&511;words[4352/4+i]=(rnd()>>>16)&511;words[8448/4+i]=1}
 const n=5000000, times=[[],[]];let checksum
 for(let t=0;t<7;t++)for(let k=0;k<2;k++){
  let m=(k+t)%2, start=process.hrtime.bigint(),z=e[m?'bench_table':'bench_direct'](n)
  let elapsed=Number(process.hrtime.bigint()-start)/n
  if(checksum===undefined)checksum=z;if(z!==checksum)throw Error('checksum')
  times[m].push(elapsed)
 }
 const med=a=>a.sort((x,y)=>x-y)[Math.floor(a.length/2)]
 console.log(JSON.stringify({checks,both_checks:512*512,wasm_bytes:bytes.length,
   direct_ns:med(times[0]),table_ns:med(times[1]),checksum,node:process.version},null,2))
}
main().catch(e=>{console.error(e);process.exitCode=1})
