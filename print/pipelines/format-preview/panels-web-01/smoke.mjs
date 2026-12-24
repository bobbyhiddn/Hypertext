import {launch} from './inspect.mjs'
const h=await launch()
try{
 let p=await h.view(1500,980,'#w003')
 await p.goto(h.url+'panels.html#w003-15')
 await p.waitForSelector('#grid[data-card=w003][aria-busy=false]')
 console.log('mode',await p.textContent('#mode'),await p.evaluate(()=>[window.origin,isSecureContext,!!crypto.subtle]))
 await p.screenshot({path:'checks/demo.png'})
 await p.locator('#file').setInputFiles('../template-02/paper01/Hypertext-Panels-15.pdf')
 await p.waitForFunction(()=>/Verified|Choose/.test(document.getElementById('message').textContent))
 console.log('pdf',await p.textContent('#message'),await p.textContent('#mode'),h.errors)
}finally{await h.close()}
