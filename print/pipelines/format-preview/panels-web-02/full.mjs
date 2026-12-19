import {launch} from './inspect.mjs'
import assert from 'node:assert/strict'
import {writeFile,readFile} from 'node:fs/promises'
import {createHash} from 'node:crypto'
const base=process.argv[2],where=base?'live':'local'
const h=await launch(base),result={checks:[],images:0,comparisons:0,widths:[],urls:[]}
const files=[['../box-02/print03','Boxes','DEF'],['../deck-03/pages01','Fit','DEF'],['../template-02/paper01','Panels','ABC']]
const until=async(p,k,g,exact)=>p.waitForFunction(({k,g,exact})=>{
 const e=document.querySelector('#grid')
 return e.dataset.card===k && e.dataset.gain==g && e.dataset.exact===String(exact) && e.getAttribute('aria-busy')==='false'
},{k,g,exact},{timeout:30000})
async function upload(p,path,prompt){
 if(!await p.locator('#open').evaluate(e=>e.open))await p.locator('summary').click()
 await p.locator('#file').setInputFiles(path)
 await p.waitForFunction(q=>document.querySelector('#message').textContent.includes(q)&&!document.querySelector('#file').disabled,prompt,{timeout:30000})
}
async function tokens(p){
 return p.$$eval('canvas',ns=>Promise.all(ns.map(async el=>{
  const data=el.getContext('2d').getImageData(0,0,el.width,el.height).data
  const rgb=new Uint8Array(el.width*el.height*3)
  for(let a=0,b=0;a<data.length;a+=4){rgb[b++]=data[a];rgb[b++]=data[a+1];rgb[b++]=data[a+2]}
  return [...new Uint8Array(await crypto.subtle.digest('SHA-256',rgb))].map(q=>q.toString(16).padStart(2,'0')).join('')
 })))
}
async function layout(p){
 const s=await p.evaluate(()=>[document.documentElement.scrollWidth-innerWidth,...Array.from(document.querySelectorAll('canvas')).filter(a=>a.offsetWidth).map(a=>a.getBoundingClientRect().width)])
 assert(s[0]<=1&&s.length>1&&s.slice(1).every(x=>x>188&&Math.abs(s[1]-x)<1),String(s))
}
try{
 const p=await h.view(1440,960,'#w003')
 p.on('request',r=>{assert.equal(r.method(),'GET');assert(r.url().startsWith(h.url));result.urls.push(r.url().slice(h.url.length))})
 await p.goto(h.url+'panels.html#w003-15');await until(p,'w003',15,false)
 assert.deepEqual(await p.evaluate(()=>[window.origin,isSecureContext,!!crypto.subtle]),['null',true,true])
 for(const g of [15,20]){
  await p.click('#gain button:nth-child('+(g===15?1:2)+')');await until(p,'w003',g,false)
  for(const [w,t] of [[320,568],[360,800],[390,844],[412,915],[568,320],[740,760],[768,1024],[1024,768],[1048,860],[1366,768],[1600,1000]]){
   await p.setViewportSize({width:w,height:t})
   for(const i of [1,2,3]){
    await p.click('#view button:nth-child('+i+')');await layout(p)
    if(w<=740 && i===1)for(const j of [1,2,3,4]){
     await p.click('#toggle button:nth-child('+j+')')
     assert(await p.locator('figure:nth-child('+j+') canvas').isVisible())
    }
   }
   result.widths.push([g,w,t])
  }
  await p.click('#view button:first-child')
  await p.screenshot({path:'checks/'+where+'-'+g+'.png',fullPage:true})
 }
 await p.selectOption('#card','l019');await until(p,'l019',20,false)
 assert.equal(await p.locator('canvas').count(),0)
 assert.match(await p.textContent('#mode'),/Fit-20/)
 const before=result.urls.length
 for(const [dir,book,letters] of files){
  for(const g of [15,20]){
   const proof=dir+'/Hypertext-'+book+'-'+g+'.pdf'
   const rows=JSON.parse(await readFile(dir+'/index-'+g+'.json','utf8'))
   await upload(p,proof,book+' +'+g+'%')
   assert.match(await p.textContent('#mode'),/Exact/)
   for(let a=0;a<16;a+=4){
    const k=rows[a].stem.substring(0,4)
    await p.selectOption('#card',k);await until(p,k,g,true)
    await layout(p)
    const labels=await p.locator('figcaption b').allTextContents()
    assert.equal(labels.slice(1).map(e=>e[0]).join(''),letters)
    const stamps=await tokens(p)
    assert.deepEqual(stamps,rows.slice(a,a+4).map(r=>r.sha),k+' '+g+book)
    result.images+=4;result.comparisons++
    if(k==='l027'||k==='w004'){
     for(const i of [2,3,1]){await p.click('#view button:nth-child('+i+')');await layout(p)}
    }
   }
   console.log(book,g,'16 matches')
  }
 }
 assert.equal(result.urls.length,before)
 const safe=await tokens(p)
 const forged=await readFile(files[0][0]+'/Hypertext-Boxes-15.pdf');forged[100]^=1
 await upload(p,{name:'Hypertext-Boxes-15.pdf',mimeType:'application/pdf',buffer:forged},'unchanged')
 assert.deepEqual(await tokens(p),safe)
 await p.click('#current');await until(p,'w003',20,false)
 await p.click('#study');await p.waitForSelector('#triptych[data-card=w003]')
 const mobile=await h.view(390,844,'#w003')
 await mobile.goto(h.url+'panels.html#w003-20');await until(mobile,'w003',20,false)
 await mobile.tap('#toggle button:nth-child(3)');await layout(mobile)
 await mobile.tap('#view button:nth-child(2)');await layout(mobile)
 await mobile.tap('#view button:first-child')
 await upload(mobile,files[1][0]+'/Hypertext-Fit-20.pdf','Fit +20%')
 await mobile.selectOption('#card','l027');await until(mobile,'l027',20,true)
 await mobile.tap('#toggle button:nth-child(4)');await layout(mobile)
 await mobile.screenshot({path:'checks/'+where+'-phone.png',fullPage:true})
 await mobile.tap('#prints');await mobile.waitForSelector('#pair[aria-busy=false]')
 assert(mobile.url().endsWith('prints.html#l027'));assert.deepEqual(h.errors,[])
 result.checks.push('exact pixels','no transfer','controls','sandbox','tamper','touch','links')
 await writeFile('checks/'+where+'-panels.json',JSON.stringify(result,null,1))
 console.log(where,result.images,result.widths.length,'PASS')
}finally{await h.close()}
