import {launch} from './inspect.mjs'
import {readFile} from 'node:fs/promises'
const h=await launch()
try{
 const p=await h.view(390,844,'#w003')
 await p.goto(h.url+'panels.html#w003-20');await p.waitForSelector('#grid[data-card=w003]')
 const bytes=await readFile('../box-02/print03/Hypertext-Boxes-15.pdf')
 bytes[100]^=1
 const f=p.locator('#file')
 for(const v of [{name:'Hypertext-Boxes-15.pdf',mimeType:'application/pdf',buffer:bytes},'../deck-03/pages01/Hypertext-Fit-20.pdf']){
  await f.setInputFiles(v)
  await p.waitForFunction(()=>!document.getElementById('file').disabled)
  console.log(await p.evaluate(()=>[document.getElementById('message').innerText,document.getElementById('message').textContent,document.getElementById('mode').textContent]))
 }
}finally{await h.close()}
