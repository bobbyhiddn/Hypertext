'use strict';
const art=$('art'),pair=$('pair'),stage=$('stage'),scrub=$('scrub'),tip=$('tip');
let sliding=matchMedia('(max-width:680px)').matches,z=1,cx=.5,cy=.5,focusKey='fit',drag=null,seq=0;
const clamp=(n,a,b)=>Math.min(b,Math.max(a,n));
function size(){
 const w=stage.clientWidth,room=stage.clientHeight-parseFloat(getComputedStyle(document.querySelector('.labels')).height)-6;
 const gap=parseFloat(getComputedStyle(pair).columnGap);
 const v=Math.max(60,Math.floor(Math.min(750,(sliding?w:(w-gap)/2),room*5/7)));
 art.style.setProperty('--w',v+'px');art.style.setProperty('--h',v*7/5+'px');
 paint();
}
function paint(){
 const b=1/(2*z);
 cx=clamp(cx,b,1-b);cy=clamp(cy,b,1-b);
 const transform='translate('+((.5-cx*z)*100)+'%,'+((.5-cy*z)*100)+'%) scale('+z+')';
 pair.querySelectorAll('img').forEach(im=>im.style.transform=transform);
 pair.classList.toggle('zoomed',z>1);
 $('percent').textContent=Math.round(z*100)+'%';
 $('minus').disabled=z<=1;$('plus').disabled=z>=4;
 for(const s of ['fit','top','text'])pressed($(s),focusKey===s);
 tip.textContent=z>1?(sliding?'Drag the card to pan. Drag the gold handle to compare.':'Drag either card to move both views together.')
 :sliding?'Drag the divider or tap a print name to see that version.':'Same 2½ × 3½ inch cut. The Christmas print fills more of the card.';
}
function inspect(key){
 focusKey=key;[z,cx,cy]=key==='top'?[2.75,1,0]:key==='text'?[2,.5,isBack(current)?.76:.67]:[1,.5,.5];
 paint();
}
function zoom(value,x=cx,y=cy){
 z=clamp(value,1,4);cx=x;cy=y;focusKey=z===1?'fit':'';paint();
}
function split(n){
 scrub.value=clamp(Math.round(n),0,100);
 art.style.setProperty('--split',scrub.value+'%');
 const side=Number(scrub.value);
 pair.classList.toggle('edge',side===0||side===100);
 for(const [id,val] of [['oldLabel',100],['newLabel',0]]){
   const b=$(id);
   b.disabled=!sliding;
   if(sliding){
     const v=side===val;
     pressed(b,v);
     b.title=v?'Restore split view':'Show only '+b.textContent;
   }else{
     b.removeAttribute('aria-pressed');b.removeAttribute('title');
   }
 }
 scrub.setAttribute('aria-valuetext',scrub.value+'% September, '+(100-scrub.value)+'% Christmas');
}
function mode(s){
 sliding=s;art.classList.toggle('sliding',s);
 $('divider').hidden=!s;pressed($('side'),!s);pressed($('slider'),s);split(50);size();
}
async function loadPair(c,view){
 const request=++seq;
 const status=$('status');
 pair.style.visibility='hidden';pair.setAttribute('aria-busy','true');
 status.textContent='';
 const images=['September','Christmas'].map((v,i)=>{
   const im=new Image();im.alt=nameOf(c)+' · '+typeOf(c)+' · '+v+' print';
   im.draggable=false;im.fetchPriority='high';im.src=file(c,i);return im;
 });
 $('text').querySelector('span').textContent=isBack(c)?'Bottom':'Text';
 inspect(view);split(50);
 const pending=setTimeout(()=>{if(seq===request)status.textContent='Loading both prints…'},170);
 try{
   await Promise.all(images.map(im=>im.decode()));
   if(request!==seq)return;
   $('then').replaceChildren(images[0]);$('now').replaceChildren(images[1]);
   size();pair.style.visibility='visible';status.textContent='';
 }catch{
   if(request!==seq)return;
   status.innerHTML='Couldn’t load both prints. <button>Try again</button>';
   status.querySelector('button').onclick=()=>loadPair(c,view);
 }finally{
   clearTimeout(pending);
   if(request===seq)pair.setAttribute('aria-busy','false');
 }
}
$('side').onclick=()=>mode(false);$('slider').onclick=()=>mode(true);
for(const s of ['fit','top','text'])$(s).onclick=()=>inspect(s);
$('minus').onclick=()=>zoom(z-.5);$('plus').onclick=()=>zoom(z+.5);
scrub.oninput=()=>split(+scrub.value);
$('oldLabel').onclick=()=>split(+scrub.value===100?50:100);
$('newLabel').onclick=()=>split(+scrub.value===0?50:0);
function move(e){
 if(!drag||drag.id!==e.pointerId)return;
 const r=drag.r;
 if(drag.slide){split(100*(e.clientX-r.left)/r.width);return}
 cx=drag.cx-(e.clientX-drag.x)/r.width/z;cy=drag.cy-(e.clientY-drag.y)/r.height/z;
 if(Math.hypot(e.clientX-drag.x,e.clientY-drag.y)>3)focusKey='';
 paint();
}
pair.addEventListener('pointerdown',e=>{
 if(e.button!==0||drag||(!sliding&&z<=1))return;
 e.preventDefault();
 const slide=sliding&&(z===1||!!e.target.closest('#divider'));
 const r=$('then').getBoundingClientRect();
 drag={slide,r,cx,cy,id:e.pointerId,x:e.clientX,y:e.clientY};
 (slide?scrub:pair).focus({preventScroll:true});
 pair.setPointerCapture(e.pointerId);
 if(!slide)pair.classList.add('dragging');
 else move(e);
});
pair.onpointermove=move;
function release(e){
 if(drag?.id!==e.pointerId)return;
 drag=null;pair.classList.remove('dragging');
}
pair.onpointerup=pair.onpointercancel=pair.onlostpointercapture=release;
pair.ondblclick=e=>{
 if(e.target===scrub)return;
 if(z>1){inspect('fit');return}
 if(sliding)return;
 const r=e.target.closest('.frame')?.getBoundingClientRect();
 if(r)zoom(2,(e.clientX-r.left)/r.width,(e.clientY-r.top)/r.height);
};
document.addEventListener('keydown',e=>{
 if(e.altKey||e.metaKey||e.ctrlKey||$('info').open)return;
 const k=e.key;
 if(e.target===query){
   if(k==='Escape'&&query.value){e.preventDefault();query.value='';renderList()}
   return;
 }
 if(k==='/'){e.preventDefault();browse(true);return}
 if(drawer.open||e.target===scrub&&k.startsWith('Arrow'))return;
 if(k==='+'||k==='=')zoom(z+.5);
 else if(k==='-')zoom(z-.5);
 else if(k==='0'||k==='Escape')inspect('fit');
 else if(k.startsWith('Arrow')&&e.target===pair&&z>1){
   cx+=k==='ArrowRight'?.065:k==='ArrowLeft'?-.065:0;
   cy+=k==='ArrowDown'?.065:k==='ArrowUp'?-.065:0;
   focusKey='';paint();
 }
 else if(k==='ArrowRight')step(1);
 else if(k==='ArrowLeft')step(-1);
 else return;
 e.preventDefault();
});
renderList();mode(sliding);choose(current);
new ResizeObserver(size).observe(stage);
