'use strict';
// The caller has to identify the exact field and check the live game first.
// Only the image served when the user-visible Download control is clicked
// can become evidence. Never fetch a URL independently or print media links.
const fs = require('node:fs');
const path = require('node:path');
const {execFileSync}=require('node:child_process');
const game='https://www.thegamecrafter.com/make/games/9DB4AB6E-E4DA-11F0-8D02-6DECCE0A6439';
function requireCheck(b,why){if(!b)throw new Error(why)}
function checkRow(r,phase){
 requireCheck(r && /^[-A-Za-z0-9]+$/.test(r.slot) && r.editor_name,'identify slot');
 requireCheck(['original','reopened'].includes(phase),'phase');
 const base=game+'/';
 requireCheck(r.editor_path.startsWith(base) && /^(PokerDeck|SmallStoutTarotInsert|SmallStoutBox|MediumCircleChit|TarotFolio|BullseyeChit)\/[a-f0-9]{8}-(?:[a-f0-9]{4}-){3}[a-f0-9]{12}$/i.test(r.editor_path.slice(base.length)),'wrong editor');
}
function media(s){
 try{
  const u=new URL(s);
  if(u.protocol!=='https:'||u.port||u.username||u.password)return false;
  const host=u.hostname,bucket=u.pathname.split('/')[1];
  if(host==='s3.amazonaws.com')return ['thegamecrafter','gamecrafter','tgc','files.thegamecrafter.com','www.thegamecrafter.com','thegamecrafter.com'].includes(bucket);
  return host==='www.thegamecrafter.com'||host==='files.thegamecrafter.com';
 }catch{return false}
}
function ledger(command,r,phase,dest){
 const data={command,slot:r.slot,editor_path:r.editor_path,editor_name:r.editor_name,field:r.field,phase,dest};
 const out=execFileSync('python3',[path.join(__dirname,'slot_io.py')],{cwd:__dirname,input:JSON.stringify(data),encoding:'utf8',stdio:['pipe','pipe','pipe']});
 return JSON.parse(out);
}
async function getFile(pg,button,r,phase){
 checkRow(r,phase);
 requireCheck(pg.url()===r.editor_path,'component moved');
 requireCheck(await button.count()===1 && await button.isVisible() && await button.isEnabled(),'Download not unique or not available');
 const dest=ledger('incoming',r,phase).dest;
 requireCheck(!fs.existsSync(dest)&&path.dirname(dest)===path.join(__dirname,'chromium-images'),'bad path');
 const ctx=pg.context();
 requireCheck(ctx.pages().length===1,'check extra pages');
 const seen=[], moved=[],downloads=[];
 function download(d){downloads.push(d)}
 function movedFrame(frame){if(frame===pg.mainFrame())moved.push(true)}
 function show(response){
  try{
   if(!response.request().isNavigationRequest() || response.frame()!==pg.mainFrame())return;
   if(response.status()!==200 || !media(response.url()))return;
   if(!/^image\/(png|jpeg|webp)(?:;|$)/i.test(response.headers()['content-type']||''))return;
   seen.push(response);
  }catch{}
 }
 pg.on('download',download); pg.on('framenavigated',movedFrame); pg.on('response',show);
 let source='';
 try{
  requireCheck(pg.url()===r.editor_path,'check component');
  await button.click({timeout:6500});
  for(let i=0;i<100 && !downloads.length && !(seen.length&&moved.length);i++)await pg.waitForTimeout(160);
  requireCheck(ctx.pages().length===1,'unexpected tab');
  if(downloads.length===1 && !moved.length && pg.url()===r.editor_path && media(downloads[0].url())){
   await downloads[0].saveAs(dest);
   source='download';
  }else{
   requireCheck(seen.length===1 && moved.length===1 && !downloads.length,'not a single image response');
   const image=seen[0];
   requireCheck(media(pg.url())&&pg.url()===image.url(),'unexpected page');
   const dims=await pg.evaluate(async()=>{
    const all=document.images;
    if(all.length!==1 || !/^image\//.test(document.contentType))return '';
    await all[0].decode();
    return all[0].naturalWidth+'x'+all[0].naturalHeight;
   });
   requireCheck(dims && image.url()===pg.url(),'not an open single image');
   const data=await image.body();
   requireCheck(image.url()===pg.url() && moved.length===1 && !downloads.length && seen.length===1,'page changed');
   requireCheck(data.length>0 && data.length<75000000,'image size');
   fs.writeFileSync(dest,data,{mode:0o600,flag:'wx'});
   source='displayed image';
  }
 }finally{
  pg.off('download',download);pg.off('framenavigated',movedFrame);pg.off('response',show);
 }
 const result=ledger('record',r,phase,dest);
 console.log(r.slot,phase,source,result.result);
 if(source==='displayed image'){
  await pg.goBack({waitUntil:'domcontentloaded',timeout:20000});
  requireCheck(pg.url()===r.editor_path,'recheck editor after download');
 }
 if(phase==='reopened')requireCheck(['identical file','identical pixels'].includes(result.result),'reopened image differs');
 return result.result;
}
module.exports={getFile,media,checkRow,game};

