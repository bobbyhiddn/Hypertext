import {launch} from './inspect.mjs'
const h=await launch(process.argv[2]),where=process.argv[2]?'live':'local'
try{
 const p=await h.view(1660,1260,'#w003')
 await p.goto(h.url+'panels.html#w003-15')
 await p.waitForSelector('#grid[data-card=w003]')
 await p.addStyleTag({content:'#grid{width:1510px;grid-template-columns:750px 750px;gap:10px} canvas{width:750px!important;border-radius:0;box-shadow:none}'})
 for(const [g,n] of [[15,1],[20,2]]){
  await p.click('#gain button:nth-child('+n+')')
  await p.waitForSelector('#grid[data-gain="'+g+'"]')
  for(const [j,s] of [...'0DEF'].entries()){
   await p.locator('#grid canvas').nth(j).screenshot({path:'checks/'+where+'-'+g+s+'.png'})
  }
 }
 if(h.errors.length)throw Error(h.errors)
}finally{await h.close()}
