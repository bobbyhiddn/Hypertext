'use strict';
(() => {
const el=id=>document.getElementById(id);
const list=selector=>Array.from(document.querySelectorAll(selector));
const txt=(id,s)=>el(id).textContent=s;
const number=i=>String(i+1).padStart(2,'0');
// Diagram coordinates show the actual reading order. Solid gold is the ability.
const layouts=[
 ['Parallel','Read the ability across the top. Each verse sits above its language.',[0,0,30,8],'M0 8H30 M0 16H30 M15 8V25'],
 ['Ledger','Read down the left. Both verses share the right column above the languages.',[0,0,15,16],'M15 0V16 M15 8H30 M0 16H30 M15 16V25'],
 ['Center','The ability has its own heading between the verses and the languages.',[0,7,30,10],'M0 7H30 M0 17H30 M15 0V7 M15 17V25'],
 ['Lexicon','The language notes come directly after the ability. Citations lead the last row.',[0,0,30,8],'M0 8H30 M0 17H30 M15 8V25'],
 ['Lines','Read the language pair, the ability, then each verse across the full width.',[0,8,30,9],'M0 8H30 M0 17H30 M0 21H30 M15 0V8'],
 ['Columns','Read the ability down the left column and continue at the top right.',[0,7,30,10],'M0 7H30 M0 17H30 M15 0V25'],
 ['Chronicle','Both verses span the card. The ability separates them from the language notes.',[0,8,30,9],'M0 4H30 M0 8H30 M0 17H30 M15 17V25'],
 ['Foot','The two languages and verses lead into a wide ability just above the facts.',[0,17,30,8],'M0 8H30 M0 17H30 M15 0V17'],
 ['Margin','Languages run along the top. The ability then runs beside the two verses.',[0,8,15,17],'M0 8H30 M15 0V25 M15 16H30'],
 ['Bookends','The two verses frame the language pair and a full-width ability.',[0,12,30,9],'M0 4H30 M0 12H30 M0 21H30 M15 4V12']
];
let index=0,key='w003',pin=null,other=null,generation=0;
const words=list('#words button');
const tabs=layouts.map(([title,route,[x,y,w,h],lines],i)=>{
 const b=document.createElement('button');
 b.id='t'+(i+1);
 b.setAttribute('role','tab');
 b.setAttribute('aria-controls','board');
 b.setAttribute('aria-label',number(i)+' '+title);
 b.title=title+' · '+route;
 // Two small dots mark the language pair even where the rows have similar heights.
 const noteY=[20.5,20.5,21,12.5,4,21,21,4,4,8][i];
 const notes='<g fill="currentColor" stroke="none"><circle cx="7.5" cy="'+noteY+'" r="1.4"/><circle cx="22.5" cy="'+noteY+'" r="1.4"/></g>';
 b.innerHTML='<b>'+number(i)+'</b><svg aria-hidden="true" viewBox="-1 -1 32 27" fill="none" stroke="currentColor" stroke-width="1.3"><rect width="30" height="25" rx="1"/><rect x="'+x+'" y="'+y+'" width="'+w+'" height="'+h+'" fill="currentColor" fill-opacity=".68" stroke="none"/><path d="'+lines+'"/>'+notes+'</svg><span>'+title+'</span>';
 b.onclick=()=>select(i,key);
 b.onkeydown=e=>{
   const jumps={ArrowRight:1,ArrowLeft:-1,ArrowUp:-5,ArrowDown:5};
   if(!Object.hasOwn(jumps,e.key)&&!['Home','End'].includes(e.key))return;
   e.preventDefault();
   const j=e.key==='Home'?0:e.key==='End'?9:(i+jumps[e.key]+10)%10;
   select(j,key);tabs[j].focus({preventScroll:true});
 };
 el('tabs').append(b);return b
});
const cache=new Map();
const getImage=async src=>{const img=new Image();img.src=src;await img.decode();return img};
function pictures(k){
 if(!cache.has(k))cache.set(k,Promise.all(['stock','ink'].map(t=>getImage(k+'-'+t+'.avif'))));
 return cache.get(k);
}
const ctx=id=>el(id).getContext('2d',{alpha:false});
function draw(data,i,stock,sheet){
 const p=ctx('panel'),c=ctx('card');
 const [positions,rules]=data.plans[i];
 // Work at integer source coordinates, then apply the September cut mapping once.
 p.save();p.translate(-52,-635);
 p.imageSmoothingEnabled=false;p.fillStyle='#fffef9';p.fillRect(52,635,929,598);
 p.fillStyle='#b68b4f';
 for(const [x,y,r,b] of rules)p.fillRect(x-1,y-1,r-x+3,b-y+3);
 positions.forEach(([x,y],n)=>{
   const [u,v,w,h,dx,dy]=data.rects[n];
   p.drawImage(sheet,u,v,w,h,x+dx,y+dy,w,h);
 });
 p.restore();
 c.imageSmoothingEnabled=true;c.imageSmoothingQuality='high';
 c.drawImage(stock,0,0,1500,2100);
 const sx=2*689/1024,sy=2*1034/1536;
 // Stock includes the outside frame. Replace only its inset, leaving both borders intact.
 c.drawImage(el('panel'),7,6,915,586,62+59*sx,16+641*sy,915*sx,586*sy);
}
function pinState(){
 const isPinned=pin===index,j=isPinned?other:pin;
 el('pin').setAttribute('aria-pressed',String(isPinned));
 el('pin').querySelector('span').textContent=isPinned?'Unpin '+number(pin):'Pin '+number(index);
 el('swap').hidden=j===null||j===index;
 if(j!==null)txt('swap',(isPinned?'Back to ':'Go to ')+number(j));
}
el('pin').onclick=()=>{
 pin=pin===index?null:index;
 other=null;pinState();
 txt('notice',pin===null?'Pin cleared.':'Layout '+number(pin)+' pinned. Pick another layout to switch between them.');
};
el('swap').onclick=()=>select(pin===index?other:pin,key);
function select(i,k,update=true){
 if(i===null||!Studies[k])return;
 if(pin!==null&&i!==pin)other=i;
 index=i;key=k;
 const seq=++generation,data=Studies[k],a=data.card,name=layouts[i][0],hash='#'+number(i)+'-'+k;
 if(update&&location.hash!==hash)location.hash=hash;
 tabs.forEach((b,j)=>{b.setAttribute('aria-selected',String(i===j));b.tabIndex=i===j?0:-1});
 words.forEach(b=>b.setAttribute('aria-pressed',String(b.dataset.key===k)));
 const board=el('board');
 board.setAttribute('aria-labelledby',tabs[i].id);board.setAttribute('aria-busy','true');
 el('error').hidden=true;
 const title=a.WORD+' · '+number(i)+' '+name;
 txt('name',name);txt('which',number(i));txt('route',layouts[i][1]);txt('caption',title);
 document.title=title+' · Hypertext';
 txt('paper',title+' · 2½ × 3½ in · Layout study');
 txt('readout',[a.WORD,a.CARD_TYPE,a.GLOSS,a.RARITY_TEXT,'Context '+a.STAT_CONTEXT,'Lore '+a.STAT_LORE,'Complexity '+a.STAT_COMPLEXITY,'Ability',a.ABILITY_TEXT,a.OT_VERSE_LINE,a.NT_VERSE_LINE,a.HEBREW,a.HEBREW_TRANSLIT,a.OT_REFS,a.GREEK,a.GREEK_TRANSLIT,a.NT_REFS,...a.TRIVIA_BULLETS,a.SERIES,a.NUMBER].join(' · '));
 el('card').setAttribute('aria-label',title);
 el('prints').href='prints.html#'+k;el('letters').href='lettering.html#'+k;
 pinState();
 if(board.dataset.key!==k){el('expand').disabled=true;delete board.dataset.view;ctx('card').clearRect(0,0,1500,2100);ctx('panel').clearRect(0,0,929,598)}
 pictures(k).then(([stock,ink])=>{
  if(seq!==generation)return;
  draw(data,i,stock,ink);
  board.dataset.view=hash.slice(1);board.dataset.key=k;
  board.setAttribute('aria-busy','false');el('expand').disabled=false;
  if(el('inspector').open)ctx('large').drawImage(el('panel'),0,0);
  txt('notice',title+'. '+layouts[i][1]);
 }).catch(()=>{
  if(seq!==generation)return;
  cache.delete(k);board.setAttribute('aria-busy','false');
  txt('error','This card could not load. Choose the Word again to retry.');el('error').hidden=false;
 });
}
words.forEach(b=>b.onclick=()=>select(index,b.dataset.key));
function address(first){
 const m=/^#(0[1-9]|10)-(w003|w004|w020|w023)$/.exec(location.hash);
 const i=m?Number(m[1])-1:0,k=m?m[2]:'w003';
 if(first||i!==index||key!==k)select(i,k,false);
}
window.addEventListener('hashchange',()=>address(false));
let path='M0 1H192';
for(let i=0;i<=32;i++)path+='M'+6*i+' 1v'+(i%16===0?12:i%8===0?9:i%4===0?7:i%2===0?5:3);
el('ticks').setAttribute('d',path);
const scale=el('scale');
function calibrate(s){
 scale.value=s;
 document.documentElement.style.setProperty('--inch',(.96*Number(scale.value))+'px');
 scale.setAttribute('aria-valuetext',scale.value+' percent');
 txt('value',scale.value+'%');
}
scale.oninput=()=>calibrate(scale.value);
el('less').onclick=()=>calibrate(+scale.value-.5);
el('more').onclick=()=>calibrate(+scale.value+.5);
el('reset').onclick=()=>calibrate(100);
el('expand').onclick=()=>{
 ctx('large').drawImage(el('panel'),0,0);
 el('inspector').showModal();el('close').focus();
};
el('close').onclick=()=>el('inspector').close();
document.addEventListener('click',e=>{if(!el('past').contains(e.target))el('past').open=false});
document.addEventListener('keydown',e=>{if(e.key==='Escape')el('past').open=false});
address(true);
})();
