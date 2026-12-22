const fs=require('node:fs')
const wasm=new WebAssembly.Instance(new WebAssembly.Module(fs.readFileSync(process.argv[2])))
const e=wasm.exports, mem=new DataView(e.memory.buffer), data=fs.readFileSync('/tmp/kh-cross.bin')
const counts={}
for(let off=0;off<data.length;off+=161*8) {
 for(let j=0;j<32;j++)mem.setBigInt64(j*8,data.readBigInt64LE(off+j*8),true)
 for(let j=0;j<128;j++)mem.setBigInt64(256+j*8,0n,true)
 try{e.kernel()}catch(err){if(!(err instanceof WebAssembly.RuntimeError))throw err}
 let status=e.status.value, expected=Number(data.readBigInt64LE(off+32*8))
 if(status!==expected)throw Error('status mismatch '+off+' '+status+' '+expected)
 counts[status]=(counts[status]||0)+1
 if(status===0)for(let j=0;j<128;j++){
  let got=mem.getBigInt64(256+j*8,true),want=data.readBigInt64LE(off+(33+j)*8)
  if(got!==want)throw Error('output mismatch '+off+' word '+j+' '+got+' '+want)
 }
}
console.log(JSON.stringify({requests:data.length/(161*8),statuses:counts,comparison:'C11 vs Wasm; all 128 output words on success'},null,2))
