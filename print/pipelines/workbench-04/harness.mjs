import {chromium} from '/home/cap/.hermit/primes/.workspaces/cap/beltbattles-artcat/BeltBattles-artcat/node_modules/playwright-core/index.mjs'
import {createServer} from 'node:http';
import {readFile,writeFile,mkdir} from 'node:fs/promises';
const root=new URL('site/',import.meta.url);
const types={js:'text/javascript',css:'text/css',html:'text/html',avif:'image/avif',webp:'image/webp'};
await mkdir('checks',{recursive:true});
export async function launch(url){
 let server;
 if(!url){
  server=createServer(async(req,res)=>{
   const path=req.url.split('?')[0].replace(/^\/hypertext\//,'')||'index.html';
   if(!/^[a-z0-9_.\/-]+$/i.test(path)||path.includes('..')||path.startsWith('/'))return res.writeHead(404).end();
   try{
    const data=await readFile(new URL(path,root));
    res.writeHead(200,{'Content-Type':types[path.split('.').at(-1)],'Content-Security-Policy':"sandbox allow-scripts allow-forms allow-downloads; object-src 'none'; base-uri 'self'"});res.end(data)
   }catch{res.writeHead(404).end()}
  });
  await new Promise(resolve=>server.listen(0,'127.0.0.1',resolve));
  url='http://127.0.0.1:'+server.address().port+'/hypertext/';
 }
 const browser=await chromium.launch({headless:true});
 const errors=[];
 async function view(width,height,hash=''){
  const p=await browser.newPage({viewport:{width,height},hasTouch:width<700,isMobile:width<700});
  p.setDefaultTimeout(10000);
  p.on('pageerror',e=>{console.log('ERROR',String(e));errors.push(String(e))});
  p.on('response',r=>{if(r.status()>=400)errors.push(r.url()+' '+r.status())});
  p.on('console',m=>{if(m.type()==='error')console.log('console',m.text().slice(0,180))});
  await p.goto(url+hash,{waitUntil:'load'});
  try{await ready(p)}catch(e){console.log('page',p.url(),await p.evaluate(()=>({txt:document.body.innerText.slice(0,520),loaded:Array.from(document.images).slice(-3).map(i=>[i.id,i.complete,i.naturalWidth]),busy:Array.from(document.querySelectorAll('[aria-busy]')).map(i=>[i.id,i.getAttribute('aria-busy')]),canvas:document.querySelectorAll('canvas').length,board:!!document.querySelector('#board'),grid:!!document.querySelector('#grid')})),errors);throw e}
  return p
 }
 return {url,browser,errors,view,close:async()=>{await browser.close();server?.close()}}
}

export async function ready(p){
 await p.waitForFunction(()=>{
 if(document.querySelector('#board'))return !!document.getElementById('board').dataset.view;
 if(document.querySelector('#grid'))return document.querySelectorAll('#grid canvas').length>0 && !document.querySelector('[aria-busy="true"]');
 if(document.querySelector('#triptych'))return document.querySelector('#triptych').getAttribute('aria-busy')==='false' && document.querySelector('#triptych').dataset.card===location.hash.slice(1) && !document.querySelector('#alert').textContent;
 if(document.querySelector('#master'))return document.getElementById('master').naturalWidth>0 && !!document.getElementById('copy').innerText;
 return document.querySelectorAll('.frame img').length===2 && document.querySelector('#pair').getAttribute('aria-busy')==='false' && document.getElementById('pair').style.visibility==='visible'
 });
 await p.evaluate(()=>new Promise(r=>requestAnimationFrame(()=>requestAnimationFrame(r))));
}
