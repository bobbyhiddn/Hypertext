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
  p.setDefaultTimeout(4500);
  p.on('pageerror',e=>{console.log('ERROR',String(e));errors.push(String(e))});
  p.on('response',r=>{if(r.status()>=400)errors.push(r.url()+' '+r.status())});
  p.on('console',m=>{if(m.type()==='error')console.log('console',m.text().slice(0,180))});
  await p.goto(url+hash,{waitUntil:'load'});
  await ready(p);
  return p
 }
 return {url,browser,errors,view,close:async()=>{await browser.close();server?.close()}}
}
export async function ready(p){
 await p.waitForFunction(()=>document.body.classList.contains('reading') ? document.getElementById('master').naturalWidth>0 && !!document.getElementById('copy').innerText : document.querySelectorAll('.frame img').length===2&&document.querySelector('#pair').getAttribute('aria-busy')==='false'&&document.getElementById('pair').style.visibility==='visible');
 await p.evaluate(()=>new Promise(r=>requestAnimationFrame(()=>requestAnimationFrame(r))));
}
export async function measure(p){
 return p.evaluate(()=>{
 const box=s=>{let {x,y,width,height}=document.querySelector(s).getBoundingClientRect();return [x,y,width,height].map(Math.round)};
 return [location.hash,innerWidth,innerHeight,box('#then'),box('#now'),box('.zoomBox'),document.querySelector('main').scrollWidth-document.querySelector('main').clientWidth,document.querySelector('main').scrollHeight-document.querySelector('main').clientHeight];
 });
}
if(process.argv[1].endsWith('inspect.mjs')){
 const h=await launch(process.argv[2]);
 try{
  for(const [w,y] of [[1366,850],[390,844],[320,568],[1024,768],[820,1060],[844,390]]){
   const p=await h.view(w,y);console.log(await measure(p));
   await p.screenshot({path:'checks/start-'+w+'.png'});await p.close()
  }
  console.log('Errors',h.errors);
 }finally{await h.close()}
}
