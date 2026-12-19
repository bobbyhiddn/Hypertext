import {launch} from './inspect.mjs'
import assert from 'node:assert/strict'
import {writeFile} from 'node:fs/promises'
const h=await launch(process.argv[2]),log={url:h.url,checks:[],views:[],cards:[]}
const end=process.argv[2]?'served':'local'
const pass=s=>{log.checks.push(s);console.log(s)}
const done=async(p,key)=>{await p.waitForFunction(key=>document.querySelector('[aria-busy=false][data-card="'+key+'"]')!==null,key)}
try{
 const p=await h.view(1366,885,'#w003')
 await p.click('.trialLink')
 await done(p,'w003')
 assert.equal(await p.locator('option').count(),120)
 assert.equal(await p.textContent('#result'),'Both sizes need work')
 await p.screenshot({path:'checks/'+end+'-Mighty.png',fullPage:true})
 await p.click('#next');await done(p,'w004');await p.click('#prev');await done(p,'w003')
 for(let id of ['w002','l002','w003','w004']){
  await p.click('[data-example='+id+']');await done(p,id)
 }
 await p.click('#prints');await p.waitForSelector('#pair[aria-busy=false]')
 assert(p.url().endsWith('prints.html#w004'))
 await p.click('.trialLink');await done(p,'w004')
 pass('Two-way history links, examples and card navigation')
 const ids=await p.locator('option').evaluateAll(a=>a.map(x=>x.value))
 assert.equal(new Set(ids).size,120)
 for(const id of ids){
   await p.selectOption('#card',id);await done(p,id)
   const v=await p.evaluate(()=>({key:document.querySelector('#triptych').dataset.card,stamp:[...document.querySelectorAll('figcaption span')].map(e=>e.textContent),canvases:[...document.querySelectorAll('canvas')].map(e=>[e.width,e.height,e.getBoundingClientRect().width]),values:document.getElementById('values').innerText,href:document.getElementById('prints').hash}))
   assert.equal(v.key,id);assert.equal(v.href,'#'+id)
   assert.equal(v.canvases.length,3)
   for(let b of v.canvases)assert(b[0]===1500&&b[1]===2100&&Math.abs(b[2]-v.canvases[0][2])<1)
   assert(!v.values.includes('NaN'));log.cards.push(v)
 }
 assert.deepEqual([1,2].map(i=>log.cards.filter(c=>c.stamp[i]==='Within frame').length),[68,63])
 pass('All 120 faces and both measured placements at equal scale')
 for(const [w,t] of [[320,568],[360,640],[390,844],[412,915],[568,320],[844,390],[768,1024],[910,690],[1024,768],[1366,768],[1600,1080]]){
  await p.setViewportSize({width:w,height:t})
  for(const id of ['w003','l002']){
   await p.selectOption('#card',id);await done(p,id)
   for(const mode of ['whole','ink']){
    await p.click('#'+mode);await done(p,id)
    const layout=await p.evaluate(()=>[document.documentElement.scrollWidth-innerWidth,...Array.from(document.querySelectorAll('canvas'),el=>Math.round(el.getBoundingClientRect().width))])
    assert(layout[0]<=1,[w,t,mode,...layout].join())
    if(mode==='ink'||w>740)assert(layout.slice(1).every(q=>q>100&&Math.abs(q-layout[1])<=1),[w,t,mode,...layout].join())
    else for(const b of await p.locator('#sizes button').all()){await b.click();assert.equal(await b.getAttribute('aria-pressed'),'true')}
    log.views.push([w,t,id,mode,layout])
    if(w===390&&id==='l002')await p.screenshot({path:'checks/'+end+'-'+id+'-'+mode+'.png',fullPage:true})
   }
   await p.click('#whole');await done(p,id)
  }
 }
 pass('11 viewport sizes in both views for Words and Lots')
 const phone=await h.view(390,844,'#type-w003-play')
 await phone.tap('.trialLink');await done(phone,'w003')
 await phone.tap('#sizes button:nth-child(3)');await phone.tap('#ink')
 await done(phone,'w003');await phone.tap('#whole');await done(phone,'w003')
 await phone.tap('#prints');await phone.waitForSelector('#pair[aria-busy=false]')
 assert(phone.url().endsWith('prints.html#w003'))
 assert.deepEqual(h.errors,[]);pass('Touch, retired links and no page or response errors')
 await writeFile('checks/study-'+end+'.json',JSON.stringify(log,null,1))
}finally{await h.close()}
