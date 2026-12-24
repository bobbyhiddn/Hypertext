import {launch} from './harness.mjs'
import {writeFile} from 'node:fs/promises';
import assert from 'node:assert/strict';
const h=await launch(process.argv[2]);
const rows=[],dir='checks/'+(process.argv[2]?'served':'local');
try{
 for(const [w,y]of [[1366,800],[360,780]]){
  for(const path of ['','#w003','#type-w038-play','prints.html#l002','lettering.html#w003','lettering.html#w004','panels.html#w003-15','workbench.html','workbench.html#10-w023']){
   const page=await h.view(w,y,path);
   const val=await page.evaluate(()=>{
    const l=document.querySelector('.worklink');
    return [location.hash,document.querySelector('#title,#what,#name,#copy')?.textContent.slice(0,85),document.querySelector('#board')?.dataset.view||null,l&&l.getBoundingClientRect().width,document.querySelector('.mast')?.scrollWidth,document.documentElement.scrollWidth]
   });
   if(path.includes('#type'))assert.equal(val[0],'#w038');
   if(path.includes('workbench'))assert.equal(val[2],path.includes('#')?'10-w023':'01-w003');
   if(!path||path.startsWith('#')||path.startsWith('prints')){
    assert.ok(val[3]>40&&val[4]<=w,JSON.stringify(val));
    if(!path){await page.locator('.worklink').click();await page.waitForSelector('#board[data-view="01-w003"]');}
   }
   rows.push([w,path,val]);await page.close();
  }
 }
 console.log('routes',rows.length,rows.slice(0,9));assert.deepEqual(h.errors,[]);
 await writeFile(dir+'/links.json',JSON.stringify(rows,null,1))
}finally{await h.close()}
