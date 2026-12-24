'use strict';
// Exercises the user-visible Download branches using simulated events only.
const {EventEmitter}=require('node:events');
const {strict:assert}=require('node:assert');
const path=require('node:path');
const fs=require('node:fs');
const cp=require('node:child_process');
const script=fs.readFileSync(path.join(__dirname,'saved_art.cjs'),'utf8');
const mediaUrl='https://s3.amazonaws.com/files.thegamecrafter.com/example';
const bad='https://s3.amazonaws.com/tgc-othercompany/example';
const examples=new Map(),calls=[];
const image=Buffer.from('fixture pixels');
const fakePath=path.join(__dirname,'chromium-images','fixture.image');
const code={exports:{}};
function fixtureExec(cmd,argv,opts){
 assert.equal(cmd,'python3');
 assert.equal(argv[0],path.join(__dirname,'slot_io.py'));
 const msg=JSON.parse(opts.input);
 calls.push(msg.command);
 if(msg.command==='incoming')return JSON.stringify({dest:fakePath});
 assert.equal(msg.dest,fakePath);
 assert.deepEqual(examples.get(msg.dest),image);
 return JSON.stringify({result:'identical file'});
}
function fakeRequire(name){
 if(name==='node:child_process')return {execFileSync:fixtureExec};
 if(name==='node:fs')return {existsSync:f=>examples.has(f),writeFileSync:(f,data,opts)=>{assert.equal(opts.flag,'wx');assert.equal(opts.mode,384);examples.set(f,data)}};
 if(name==='node:path')return path;
 throw Error('unexpected module');
}
require('node:vm').runInNewContext(script,{require:fakeRequire,console,module:code,URL,__dirname});
const {checkRow,getFile,media,game}=code.exports;
const row={slot:'W001',editor_path:game+'/PokerDeck/2FA1E46A-A3D0-11F1-8E5E-342FB7FD2758',editor_name:'card_001',field:'Face'};
for(const u of [bad,'http://s3.amazonaws.com/tgc/x','https://s3.amazonaws.com/other/x','https://www.thegamecrafter.com.example.invalid/x','https://s3.amazonaws.com.example.invalid/tgc/x'])assert(!media(u));
for(const badPath of [game+'/PokerDeck/000',row.editor_path+'?other',row.editor_path.replace('9DB4','0DB4'),row.editor_path.replace('https:','http:')]){
 assert.throws(()=>checkRow({...row,editor_path:badPath},'original'))
}
assert.throws(()=>checkRow(row,'pending'));
async function test(mode){
 examples.clear(); calls.length=0;
 const pg=new EventEmitter();
 let here=row.editor_path;
 pg.context=()=>({pages:()=>[pg]});
 pg.url=()=>here;pg.waitForTimeout=async()=>{};
 pg.goBack=async()=>{here=row.editor_path};
 pg.mainFrame=()=>pg;
 pg.evaluate=async()=>mode==='html'?'':'825x1125';
 const button={count:async()=>mode==='ambiguous'?2:1,isVisible:async()=>true,isEnabled:async()=>true,click:async()=>{
  if(mode==='file'){
   pg.emit('download',{url:()=>mediaUrl,saveAs:async f=>examples.set(f,image)});
   return;
  }
  here=mode==='wrong'?bad:mediaUrl;
  const response={request:()=>({isNavigationRequest:()=>true}),frame:()=>pg,status:()=>200,url:()=>here,headers:()=>({'content-type':'image/png'}),body:async()=>image};
  pg.emit('response',response);pg.emit('framenavigated',pg);
  if(mode==='double')pg.emit('response',response);
 }};
 try{
  await getFile(pg,button,row,'reopened');
  assert(['file','inline'].includes(mode));
  assert.deepEqual(calls,['incoming','record']);
  assert.equal(pg.url(),row.editor_path);
 }catch(e){
  if(['file','inline'].includes(mode))throw e;
  assert(!calls.includes('record'));assert(!examples.size);
 }
 assert.equal(pg.eventNames().length,0);
}
(async()=>{for(const mode of ['file','inline','html','wrong','ambiguous','double'])await test(mode);
 console.log('Offline only. Both image paths and four refusals passed. No browser opened or evidence files written.');
})().catch(e=>{console.log(e.message);process.exitCode=1});
