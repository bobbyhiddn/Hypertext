import {launch} from './inspect.mjs'
import {writeFile,readFile} from 'node:fs/promises'
import assert from 'node:assert/strict'
const h=await launch(process.argv[2]);
const mode=process.argv[2]?'public':'preview';
const report={url:h.url,mode,checks:[],cards:0,views:[]};
const pass=n=>{console.log('PASS',n);report.checks.push(n)};
const ready=async (p,id)=>{await p.waitForFunction(k=>typeof active!=='undefined'&&active?.id===k&&document.querySelector('#deck[aria-busy=false]')&&document.querySelector('#error').hidden,id);};
const bounds=async p=>{
 const r=await p.evaluate(()=>[innerWidth,innerHeight,active.id,closeUp,document.documentElement.scrollWidth,...Array.from(document.querySelectorAll('canvas')).filter(n=>n.clientWidth).map(n=>[n.clientWidth,n.clientHeight])]);
 const [w,y,k,d,dx,...boxes]=r;report.views.push(r);
 assert.ok(dx<=w+1,'horizontal scroll '+r);
 assert.ok(boxes.length===(d||w>730?3:1),'figure count '+r);
 assert.equal(new Set(boxes.map(b=>b[0])).size,1);
 if(!d) for(const [x,h] of boxes)assert.ok(Math.abs(x*1.4-h)<=1.6,'ratio '+r);
}
try{
 const p=await h.view(1440,900);await ready(p,'w003');await bounds(p);
 assert.deepEqual(await p.locator('figcaption span').allTextContents(),['x-height 0.85 mm','x-height 0.97 mm','x-height 1.02 mm']);
 await p.screenshot({path:'checks/'+mode+'-cards.png'});
 await p.click('#detail');await p.waitForURL(/#type-w003-play$/);await bounds(p);
 await p.screenshot({path:'checks/'+mode+'-Mighty.png'});
 await p.reload();await ready(p,'w003');assert.ok(await p.evaluate(()=>closeUp));
 await p.click('[data-id=w004]');await ready(p,'w004');
 await p.click('#how');await p.keyboard.press('Escape');await p.click('#whole');
 await p.click('#browse');assert.equal(await p.locator('#results button').count(),120);
 await p.click('[data-kind=l]');assert.equal(await p.locator('#results button').count(),30);
 await p.fill('#query','pentateuch');await p.press('#query','Enter');await ready(p,'l002');
 await p.screenshot({path:'checks/'+mode+'-Lot.png'});
 await p.click('#older');await p.waitForSelector('#pair[aria-busy=false]');
 assert.ok(p.url().endsWith('prints.html#l002'));
 await p.click('#returnType');await ready(p,'l002');
 pass('Direct links, zoom, current card preserved in print history, search, keyboard, filters and counts');
 const pdf=await Promise.all([p.waitForEvent('download',{timeout:6500}),p.click('a.paper')]);
 const data=await readFile(await pdf[0].path());assert.deepEqual(data,await readFile('checks/Mighty-Scatter.pdf'));pass('Browser PDF download matches the checked sheet');
 const info=await p.evaluate(async()=>{
   const out=[];
   for(const card of catalog){
    await load(card);
    const t=trials[card.id],v=Array.from(document.querySelectorAll('canvas'));
    if(!baseImage||!$('error').hidden||$('deck').getAttribute('aria-busy')!=='false')throw Error(card.id+' failed');
    if(v.length!==3||v.some(x=>!x.width||!x.height||!x.getAttribute('aria-label').startsWith(nameOf(card))))throw Error(card.id+' surfaces');
    if(t.slice(1).some(r=>!r[0].some(op=>op[0]==='t')))throw Error(card.id+' missing type');
    out.push(card.id);
   }
   return [out.length,new Set(out).size];
 });
 assert.deepEqual(info,[120,120]);report.cards=120;pass('120 originals and 240 variants rendered in browser');
 await p.close();
 const m=await h.view(390,844,'#type-w003');await ready(m,'w003');
 for(const n of [0,1,2]){await m.tap('[data-n="'+n+'"]');assert.equal(await m.evaluate(()=>selected),n);await bounds(m)}
 await m.screenshot({path:'checks/'+mode+'-phone.png',fullPage:true});
 await m.tap('#detail');await m.tap('#next');await ready(m,'w004');await bounds(m);
 await m.tap('#browse');await m.fill('#query','creation');await m.tap('#results button');await ready(m,'l027');
 await m.tap('#whole');await bounds(m);
 await m.tap('#browse');await m.fill('#query','congregation');await m.tap('#results button');await ready(m,'l015');
 for(const [w,y] of [[320,568],[360,640],[375,667],[390,844],[412,915],[568,320],[844,390],[768,1024],[910,690],[1024,768],[1366,768],[1600,1080]]){
   await m.setViewportSize({width:w,height:y});await m.waitForTimeout(170);
   for(const b of ['whole','detail']){await m.click('#'+b);await m.waitForTimeout(45);await bounds(m)}
 }
 await m.close();pass('Version switches, phone search and both views at twelve sizes');
 const old=await h.view(1366,830,'prints.html#w038');
 await old.goto(h.url+'#w038');await old.waitForURL(/prints.html#w038/);
 await old.waitForSelector('#pair[aria-busy=false]');await old.close();
 pass('Original bookmarked print links remain valid');
 assert.deepEqual(h.errors,[]);pass('No page or response errors');
 await writeFile('checks/'+mode+'-comparison.json',JSON.stringify(report,null,2)+'\n');
}finally{await h.close()}
