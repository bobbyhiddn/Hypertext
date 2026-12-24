import {launch} from './inspect.mjs'
const h=await launch(process.argv[2]);
try{
 for(const [width,height] of [[1440,900],[390,844],[320,568],[1024,768],[844,390]]){
  const p=await h.view(width,height);
  for (const type of ['whole','detail']){
    await p.click('#'+type);
    const result=await p.evaluate(()=>[document.documentElement.scrollWidth,document.documentElement.scrollHeight,...Array.from(document.querySelectorAll('canvas')).map(c=>[c.clientWidth,c.clientHeight])]);
    console.log(width,height,type,result);
    if(width!==844)await p.screenshot({path:'checks/'+type+width+'.png',fullPage:true})
  }
  await p.close();
 }
 console.log('errors',h.errors)
}finally{await h.close()}
