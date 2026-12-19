import {launch,ready} from './harness.mjs';
import {writeFile,mkdir} from 'node:fs/promises';
import {createHash} from 'node:crypto';
import assert from 'node:assert/strict';
const h=await launch(process.argv[2]);
const mode=process.argv[2]?'served':'local',dir='checks/'+mode;
const names=['w003','w004','w020','w023'];
const hash=(i,k)=>String(i).padStart(2,'0')+'-'+k;
const logs=[];
await mkdir(dir,{recursive:true});
const wait=async(p,i,k)=>p.waitForFunction(s=>document.querySelector('#board').dataset.view===s&&document.querySelector('#board').getAttribute('aria-busy')==='false',hash(i,k));
const set=async(p,n)=>p.locator('#scale').evaluate((e,n)=>{e.value=n;e.dispatchEvent(new Event('input'))},n);
const measure=p=>p.evaluate(()=>{
 const pick=s=>document.querySelector(s),all=s=>Array.from(document.querySelectorAll(s));
 const rect=s=>{let {x,y,width,height}=pick(s).getBoundingClientRect();return [x+scrollX,y+scrollY,width,height]};
 return {hash:location.hash,tab:pick('[role=tab][aria-selected=true]').id,key:pick('#words [aria-pressed=true]').dataset.key,scale:+pick('#scale').value,card:rect('#card'),ruler:rect('#ruler'),size:document.documentElement.scrollWidth,clear:pick('#error').hidden,content:pick('#readout').innerText.length,count:all('[role=tab]').length,active:all('[role=tab][tabindex="0"]').length,words:all('#words button').length,fit:all('[role=tab]').every(t=>{const b=t.getBoundingClientRect();return b.left>=0&&b.right<=innerWidth+.1&&b.width>=42&&b.height>=42}),overflow:all('#tools,.actions,#tabs,#words').filter(t=>t.clientWidth+1<t.scrollWidth).map(t=>t.id)}
});
function verify(a,width,i,k,n=100){
 assert.equal(a.tab,'t'+i);assert.equal(a.key,k);assert.equal(a.scale,n);
 assert.equal(a.count,10);assert.equal(a.active,1);assert.equal(a.words,4);
 assert.equal(a.hash,'#'+hash(i,k));assert.ok(a.fit&&a.clear&&a.content>400);
 assert.ok(a.size<=width,JSON.stringify(a));assert.deepEqual(a.overflow,[]);
 for(const [actual,nominal]of [[a.card[2],240],[a.card[3],336],[a.ruler[2],192]])assert.ok(Math.abs(actual-nominal*n/100)<.04,JSON.stringify(a));
}
async function interaction(w,height){
 const p=await h.view(w,height,'workbench.html#01-w003');
 const press=s=>w<700?p.locator(s).tap():p.locator(s).click();
 const base=await measure(p);verify(base,w,1,names[0]);
 for(const k of names){
  await press('#words [data-key="'+k+'"]');
  const digests=new Set();
  for(let i=1;i<=10;i++){
   await press('#t'+i);await wait(p,i,k);
   const a=await measure(p);verify(a,w,i,k);
   assert.deepEqual(a.card,base.card);assert.deepEqual(a.ruler,base.ruler);
   const img=await p.locator('#card').screenshot();
   const digest=createHash('sha256').update(img).digest('hex');
   digests.add(digest);logs.push([w,hash(i,k),a.card,digest]);
  }
  assert.equal(digests.size,10);
 }
 await press('#pin');await press('#t3');await press('#swap');await wait(p,10,names[3]);
 await press('#swap');await wait(p,3,names[3]);
 await set(p,112.5);await press('#t6');await wait(p,6,names[3]);
 verify(await measure(p),w,6,names[3],112.5);
 await press('#more');verify(await measure(p),w,6,names[3],113);
 await press('#less');verify(await measure(p),w,6,names[3],112.5);
 await press('#words [data-key=w020]');await wait(p,6,names[2]);verify(await measure(p),w,6,names[2],112.5);
 for(const n of [50,83,150,225]){await set(p,n);verify(await measure(p),w,6,names[2],n)}
 await press('#reset');verify(await measure(p),w,6,names[2]);
 await press('#expand');assert.ok(await p.locator('#inspector').isVisible());await press('#close');
 await p.locator('#t6').focus();
 for(const [event,i] of [['ArrowRight',7],['ArrowLeft',6],['ArrowUp',1],['ArrowDown',6],['End',10],['ArrowRight',1],['ArrowLeft',10],['Home',1]]){
   await p.keyboard.press(event);await wait(p,i,names[2]);assert.equal(await p.evaluate(()=>document.activeElement.id),'t'+i)
 }
 await press('#t9');await wait(p,9,names[2]);await p.reload();await wait(p,9,names[2]);verify(await measure(p),w,9,names[2]);
 await p.evaluate(()=>{for(const b of document.querySelectorAll('#words button'))b.click();document.querySelector('#t4').click()});
 await wait(p,4,names[3]);verify(await measure(p),w,4,names[3]);
 await set(p,150);await p.emulateMedia({media:'print'});
 const a=await measure(p);assert.deepEqual(a.card.slice(-2),[240,336]);assert.equal(a.ruler[2],192);
 if(w>700)await p.pdf({path:dir+'/print-check.pdf',format:'Letter',printBackground:true});
 await p.close();console.log(w,'40 unique views, no shift, scale, pin, keys, dialog, hash, print passed');
}
try{
 for(const [w,y]of [[1366,768],[390,844],[320,568]])await interaction(w,y);
 assert.deepEqual(h.errors,[]);await writeFile(dir+'/visits.json',JSON.stringify(logs));
}finally{await h.close()}
