import {launch,ready} from './inspect.mjs'
import assert from 'node:assert/strict'
const h=await launch(process.argv[2])
try{
for(const [i,k] of ['#type-w003-play','#type-w003','prints.html#w038','prints.html#type-l002-play','#w002','#l002','#w000','#l000'].entries()){
 const p=await h.view(i%2?390:1366,i%2?844:850,k)
 const id=k.match(/[wl]\d{3}/)[0]
 assert(p.url().endsWith('#'+id))
 assert.deepEqual(await p.$$eval('.frame img',imgs=>imgs.map(im=>im.src.split('/').pop().split('.')[0])),[id+'-0',id+'-1'])
 console.log(k,await p.textContent('#title'))
 await p.close()
}
assert.deepEqual(h.errors,[])
}finally{await h.close()}
