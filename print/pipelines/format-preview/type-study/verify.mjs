import {launch,ready,measure} from './inspect.mjs'
import assert from 'node:assert/strict'
import {writeFile} from 'node:fs/promises'
const h=await launch(process.argv[2]);
const view=h.view;h.view=(w,y,hash='')=>view(w,y,'prints.html'+hash);
const report={url:h.url,at:new Date().toISOString(),sizes:[],checks:[]};
function pass(name){report.checks.push(name);console.log('PASS',name)}
const value=p=>p.$eval('#scrub',e=>Number(e.value));
const named=async(p,key)=>{
 await ready(p);
 const names=await p.$$eval('.frame img',imgs=>imgs.map(el=>el.src.split('/').pop().split('.')[0]));
 assert.deepEqual(names,[key+'-0',key+'-1']);assert.ok(p.url().endsWith('#'+key));
}
const layout=async p=>{
 const a=await measure(p);report.sizes.push(a);
 const [,w,y,b,c,d,dx,dy]=a;
 if(dx||dy>2)console.log('scroll',a);
 assert(dx<=1&&dy<=2,'overflow '+a);
 assert(Math.abs(b[2]*1.4-b[3])<1.5&&b[2]===c[2]&&b[3]===c[3]);
 for(const [x,t,v,height] of [b,c,d])assert(x>=0&&x+v<=w+1&&t>=0&&t+height<=y+1,'bounds '+a);
 assert(b[1]+b[3]<d[1]);
}
async function drag(p,start,end){
 await p.mouse.move(...start);await p.mouse.down();await p.mouse.move(...end,{steps:6});await p.mouse.up();
}
try{
 const p=await h.view(1400,890);await named(p,'w002');await layout(p);
 assert.equal(await p.locator('#list .entry').count(),122);
 const deck=await p.evaluate(async()=>{
   const files=Array.from(document.querySelectorAll('.entry img'),im=>im.src).flatMap(n=>[n,n.replace('-1.','-0.')]);
   for(let n=0;n<files.length;n+=8)await Promise.all(files.slice(n,n+8).map(async src=>{
     const im=new Image();im.src=src;await im.decode();
     if(im.naturalWidth*7!==im.naturalHeight*5)throw Error('aspect '+src);
   }));
   return new Set(files).size;
 });
 assert.equal(deck,244);pass('All 244 print images decode at 5:7');
 for(const [f,n] of [['w',90],['l',30],['b',2],['all',122]]){
   await p.click('[data-filter="'+f+'"]');assert.equal(await p.locator('.entry').count(),n);
 }
 await p.fill('#query','covenant');assert.equal(await p.locator('.entry').count(),2);
 await p.fill('#query','999');await p.click('#clear');
 await p.fill('#query','soDom');await p.press('#query','Enter');await named(p,'w038');
 await p.click('#top');assert.equal(await p.textContent('#percent'),'275%');
 const before=await p.$eval('#then img',e=>e.style.transform);
 const b=await p.locator('#then').boundingBox();
 await drag(p,[b.x+100,b.y+170],[b.x+155,b.y+90]);
 const after=await p.$$eval('.frame img',a=>a.map(v=>v.style.transform));
 assert.equal(after[0],after[1]);assert.notEqual(after[0],before);
 await p.click('#text');await p.click('#plus');await p.click('#minus');await p.click('#fit');
 await p.click('#openInfo');await p.click('[data-demo=w003]');await named(p,'w003');
 assert.equal(await p.textContent('#percent'),'200%');
 await p.click('#item-l002');await named(p,'l002');await p.click('#prev');await named(p,'w038');
 await p.evaluate(()=>['w003','l027','w000','l000','w002'].forEach(id=>document.getElementById('item-'+id).click()));
 await named(p,'w002');pass('Filters, search, print notes, both zoomed views, linked panning, rapid changes');
 await p.click('#slider');await layout(p);
 await p.locator('#scrub').focus();await p.keyboard.press('ArrowRight');assert.equal(await value(p),51);
 await p.click('#side');
 await p.close();
 const m=await h.view(390,844,'#w038');await named(m,'w038');await layout(m);
 const rect=await m.locator('#pair').boundingBox();
 const at=(x,y)=>[rect.x+x*rect.width,rect.y+y*rect.height];
 await drag(m,at(.5,.5),at(.22,.5));assert(Math.abs(await value(m)-22)<=1);
 await m.tap('#newLabel');assert.equal(await value(m),0);
 await m.tap('#oldLabel');assert.equal(await value(m),100);
 await m.tap('#oldLabel');assert.equal(await value(m),50);
 await m.tap('#top');await drag(m,at(.5,.5),at(.72,.52));assert(Math.abs(await value(m)-72)<=1);
 await m.tap('#text');await m.tap('#fit');
 await m.tap('#browse');await m.tap('[data-filter=l]');await m.tap('#item-l002');
 await named(m,'l002');await m.tap('#side');await layout(m);
 await m.tap('#browse');await m.tap('[data-filter=b]');await m.tap('#item-w000');
 await named(m,'w000');
 await m.waitForTimeout(140);
 console.log(await m.evaluate(()=>{
   let b=document.querySelector('#next').getBoundingClientRect();
   return {width:innerWidth,height:innerHeight,v:visualViewport.scale,offset:visualViewport.offsetTop,scroll:scrollY,button:b.toJSON(),hit:document.elementsFromPoint(b.left+b.width/2,b.top+b.height/2).map(e=>e.tagName+e.id),drawer:document.getElementById('drawer').open};
 }));
 await m.screenshot({path:'checks/back.png'});
 await m.tap('#next');await named(m,'l000');
 await m.tap('#slider');await m.tap('#browse');await m.fill('#query','congregation');await m.tap('#item-l015');
 await named(m,'l015');pass('Phone deep link, slider, single-print toggles, both backs and Lot selection');
 for(const [width,height] of [[320,568],[360,640],[390,844],[412,915],[568,320],[844,390],[768,1024],[910,690],[1024,768],[1366,768],[1600,1080]]){
   await m.setViewportSize({width,height});await m.waitForTimeout(65);
   for(const id of ['side','slider']){await m.click('#'+id);await ready(m);await layout(m)}
 }
 await m.close();pass('Both modes fit 11 phone, tablet and desktop sizes');
 assert.deepEqual(h.errors,[]);pass('No browser or response errors');
 await writeFile('checks/'+(process.argv[2]?'served':'local')+'.json',JSON.stringify(report,null,2));
}finally{await h.close()}
