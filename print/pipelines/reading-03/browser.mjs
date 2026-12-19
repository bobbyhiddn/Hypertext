import {chromium} from '/home/cap/.hermit/primes/.workspaces/cap/beltbattles-artcat/BeltBattles-artcat/node_modules/playwright-core/index.mjs'
import {readFile,writeFile,stat,realpath} from 'node:fs/promises'
import {fileURLToPath} from 'node:url'
import assert from 'node:assert/strict'
import {createHash} from 'node:crypto'
const entry=new URL('index.html',import.meta.url)
const base=new URL('../',entry)
const read=async name=>JSON.parse(await readFile(new URL(name,entry),'utf8'))
const regions=await read('views.json')
const key=await read('hands01/key.json')
const cards=await read('../format-preview/matched-01/cards.json')
const suite=await read('../illustrated/fold-03/together.json')
const hash=async path=>createHash('sha256').update(await readFile(path)).digest('hex')
const widths=[320,360,390,412,568,576,740,768,1024,1048,1366,1600]
const errors=[],unique=new Set(),urls=new Set(),summary={widths}
const b=await chromium.launch({headless:true})
async function ready(p,k,g){
 await p.waitForFunction(([k,g])=>{
  const grid=document.getElementById('grid')
  return grid.dataset.id===k&&grid.dataset.gain===g&&grid.getAttribute('aria-busy')==='false'
 },[k,g],{timeout:15000})
}
async function create(w,hash){
 const p=await b.newPage({viewport:{width:w,height:840},isMobile:w<575,hasTouch:w<575})
 p.setDefaultTimeout(6500)
 p.on('pageerror',e=>errors.push(String(e)))
 p.on('request',r=>{urls.add(r.url());if(!r.url().startsWith(base.href)||r.method()!=='GET')errors.push(r.url())})
 p.on('requestfailed',r=>{if(r.failure()?.errorText!=='net::ERR_ABORTED')errors.push(r.url())})
 await p.goto(entry.href+hash)
 return p
}
async function bounds(p,k,v){
 const o=await p.evaluate(()=>{
  const box=e=>e.getBoundingClientRect()
  return {overflow:document.documentElement.scrollWidth-innerWidth,width:innerWidth,
   box:[...document.querySelectorAll('.crop')].filter(e=>e.offsetWidth).map(e=>{
    const a=box(e),i=box(e.firstChild)
    return [i.width,1050*(a.top-i.top)/i.height,1050*(a.bottom-i.top)/i.height]
   })}
 })
 assert.ok(o.overflow<=1,JSON.stringify(o))
 assert.equal(o.box.length,o.width<=575?1:4)
 const [a,z]=v==='full'?[0,1050]:regions[k[0]+'-'+v].view
 for(const [w,y,b] of o.box)assert(w>=235&&Math.abs(w-o.box[0][0])<1&&Math.abs(y-a)<.5&&Math.abs(z-b)<.5,JSON.stringify([k,v,o]))
}
async function links(p){
 const a=await p.$$eval('a',as=>as.map(a=>a.href))
 let files=0
 for(const addr of a){
  assert(addr.startsWith(base.href))
  const path=new URL(addr)
  if(path.hash){
   assert.equal(await p.locator(path.hash).count(),1)
   continue
  }
  assert((await realpath(path)).startsWith(fileURLToPath(base)))
  assert((await stat(path)).isFile())
  if(/\.pdf$/.test(addr)){
   const code=/Hypertext-([DEF]\d+)\.pdf/.exec(addr)?.[1]
   const t=/Hand-([A-G])\.pdf/.exec(addr)?.[1]
   if(code)assert.equal(await hash(path),suite.cases[code].sha)
   if(t)assert.equal(await hash(path),key[t].sha)
   if(addr.includes('Folding-Guide-03'))assert.equal(await hash(path),suite.guide)
  }
  files++
 }
 summary.links=a.length
 summary.fileLinks=files
 assert.equal(await p.locator('#decks a').count(),6)
 assert.equal(await p.locator('#hands a').count(),7)
 await p.click('summary')
 const table=await p.$$eval('#key tr',rows=>rows.map(r=>[...r.cells].map(c=>c.textContent)))
 assert.deepEqual(table[0],['Card',...Object.keys(key)])
 assert.equal(table.length,9)
 for(const [n,...opts] of table.slice(1))assert.deepEqual(opts,Object.values(key).map(h=>{
  const code=h.cards.find(q=>q.label===n).option
  return code==='C'?'Old':code
 }))
}
async function library(p){
 const all=await p.$$eval('#pick option',options=>options.map(o=>o.value))
 assert.deepEqual(all,cards.cases.D15.map(r=>r.id))
 for(const g of ['15','20']){
  await p.click('#gain [data-g="'+g+'"]')
  for(const k of all){
   await p.selectOption('#pick',k)
   await ready(p,k,g)
   const list=await p.$$eval('.frame img',ns=>ns.map(i=>[i.dataset.option,i.currentSrc,i.naturalWidth,i.naturalHeight]))
   assert.deepEqual(list.map(x=>x[0]),['C','D'+g,'E'+g,'F'+g])
   for(const [code,url,x,y] of list){
    assert.equal(x,750);assert.equal(y,1050)
    const ref=code==='C'?null:cards.cases[code].find(r=>r.id===k)
    const rel=ref?'../format-preview/'+ref.source+'/'+ref.stem+'.png':'christmas/'+k+'.png'
    assert.equal(new URL(rel,entry).href,url)
    unique.add(url)
   }
  }
 }
 assert.equal(unique.size,840)
 summary.comparisons=240;summary.images=unique.size
}
async function responsive(p){
 await p.selectOption('#pick','w003')
 await ready(p,'w003','20')
 for(const w of widths){
  await p.setViewportSize({width:w,height:w===568?320:840})
  for(const k of ['w003','l027']){
   await p.selectOption('#pick',k);await ready(p,k,'20')
   for(const v of ['full','play','lower']){
    await p.click('#focus [data-v="'+v+'"]');await bounds(p,k,v)
   }
  }
 }
}
async function touch(){
 const p=await create(390,'#l002-15-play-E')
 await ready(p,'l002','15')
 await bounds(p,'l002','play')
 for(const l of ['E','F','C','D']){
  await p.tap('#choices [data-l="'+l+'"]')
  assert.equal(await p.locator('.frame.shown img').getAttribute('data-option'),l==='C'?'C':l+'15')
 }
 await p.tap('.frame.shown')
 for(const c of ['C','D15','F20','E15','D20','F15','E20']){
  await p.tap('#versions [data-code="'+c+'"]')
  assert(await p.evaluate(async()=>{const im=document.getElementById('large');await im.decode();return im.naturalWidth===750&&im.naturalHeight===1050}))
  assert.equal(await p.locator('#large').getAttribute('src'),await p.evaluate(c=>shelf.cards.find(t=>t.id==='l002').paths[c],c))
 }
 await p.tap('#close')
 await p.tap('#next')
 await ready(p,'l003','15')
 await p.tap('#prev')
 await ready(p,'l002','15')
 await p.reload();await ready(p,'l002','15')
 await p.selectOption('#pick','l030')
 await ready(p,'l030','15')
 await p.tap('#next')
 await ready(p,'w001','15')
 await p.tap('#prev')
 await ready(p,'l030','15')
 await p.close()
 summary.touch=true
}
try{
 const p=await create(1366,'')
 await ready(p,'w003','15')
 await links(p)
 await library(p)
 await responsive(p)
 await touch()
 assert.deepEqual(errors,[])
 summary.requestsOutsideKit=0
 summary.localFiles=urls.size
 console.log(summary)
 await writeFile('checks/browser.json',JSON.stringify(summary,null,1)+'\n')
}finally{await b.close()}
