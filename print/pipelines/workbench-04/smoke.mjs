import {launch} from './harness.mjs';
const h=await launch(process.argv[2]);
try{
 for(const [width,height] of [[1366,768],[390,844],[320,568],[768,1024],[1440,900]]){
  const p=await h.view(width,height,'workbench.html#01-w003');
  console.log(await p.evaluate(()=>{
    const box=s=>{let{x,y,width,height}=document.querySelector(s).getBoundingClientRect();return [x,y,width,height].map(Math.round)};
    return [document.querySelector('#board').dataset.view,innerWidth,document.documentElement.scrollWidth,innerHeight,box('#tabs'),box('#card'),box('#panel'),box('#ruler'),box('#scale'),box('#t10')];
  }));
  await p.screenshot({path:'checks/screen-'+width+'.png',fullPage:true});await p.close()
 }
 console.log(h.errors);
}finally{await h.close()}
