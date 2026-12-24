import {launch} from './harness.mjs';
import {writeFile,mkdir} from 'node:fs/promises';
import assert from 'node:assert/strict';
const h=await launch(process.argv[2]);
const mode=process.argv[2]?'served':'local',dir='checks/'+mode+'/pixels';
await mkdir(dir,{recursive:true});
try{
 const page=await h.view(1680,1260,'workbench.html#01-w003');
 // Test captures change display size in this isolated page, never in the published files.
 await page.addStyleTag({content:'body{margin:0!important}#card,#panel{position:fixed!important;left:0!important;top:0!important;z-index:1000!important;width:750px!important;height:1050px!important;border:0!important}#panel{width:929px!important;height:598px!important;left:750px!important}'});
 for(const key of ['w003','w004','w020','w023']){
  await page.evaluate(key=>document.querySelector('#words [data-key="'+key+'"]').click(),key);
  for(let i=1;i<=10;i++){
   const tag=String(i).padStart(2,'0')+'-'+key;
   await page.evaluate(i=>document.getElementById('t'+i).click(),i);
   await page.waitForFunction(tag=>document.querySelector('#board').dataset.view===tag,tag);
   await page.screenshot({path:dir+'/'+tag+'.png',clip:{x:0,y:0,width:1679,height:1050}})
  }
 }
 await page.close();
 const old=await h.view(1280,800,'prints.html#w002');
 const dimensions=await old.evaluate(async()=>{
   const result=[];
   for(const {id,ext}of cards){
    for(const i of [0,1]){
     const img=new Image();img.src='cards/'+id+'-'+i+'.'+ext;await img.decode();
     result.push([id,i,img.naturalWidth,img.naturalHeight])
    }
   }
   return result;
 });
 assert.equal(dimensions.length,244);
 assert.equal(dimensions.filter(a=>a[2]===750&&a[3]===1050).length,14);
 assert.equal(dimensions.filter(a=>a[2]===560&&a[3]===784).length,230);
 await writeFile(dir+'/history.json',JSON.stringify(dimensions));await old.close();
 assert.deepEqual(h.errors,[]);console.log('40 screen pairs, 244 decoded comparisons')
}finally{await h.close()}
