import {launch} from './inspect.mjs'
import assert from 'node:assert/strict'
const h=await launch(process.argv[2])
try{
 const p=await h.view(1500,980,'#w003')
 await p.goto(h.url+'panels.html#w003-15')
 await p.waitForSelector('#grid[data-card=w003][aria-busy=false]')
 console.log('viewer',await p.textContent('#mode'),await p.evaluate(()=>[window.origin,isSecureContext,!!crypto.subtle]))
 await p.screenshot({path:'checks/demo.png'})
 await p.locator('#file').setInputFiles('../box-02/print03/Hypertext-Boxes-15.pdf')
 await p.waitForFunction(()=>/Verified|Choose/.test(document.getElementById('message').textContent),null,{timeout:25000})
 console.log('pdf',await p.textContent('#message'),await p.textContent('#mode'),h.errors)
 assert.deepEqual(h.errors,[])
 assert.match(await p.textContent('#message'),/Verified/)
}finally{await h.close()}
