'use strict';
const q=id=>document.getElementById(id);
const cards=shelf.cards;
const names={C:'Christmas',D:'Title band',E:'Stacked',F:'Columns'};
const hints={
 w003:'Find who chooses the discard and which Words meet the LORE test.',
 w004:'Find the extra draw and its condition. Follow the left column first in F.',
 w008:'Read both references, the script and three facts. The new text drops the extra “they” from the original.',
 w013:'Check where the lowest line meets the rule.',
 w011:'Check the baseline of the last two letters of LORE.',
 w020:'Check the T in Tower and the g in Pages.',
 w052:'Look closely at the dot over i and the descending p in the line above.',
 w057:'Follow both phrases about your hand across the line breaks.',
 l002:'Match all five slots. The guide uses the same five symbols.',
 l019:'Check the plus after the fourth slot, restored across all six proofs.',
 l027:'Check the fine gold brace and the final pair of slots.'
};
const titles=['C','D','E','F'];
const option=(v,t)=>new Option(t,v);
const button=(t,fn)=>{const b=document.createElement('button');b.type='button';b.textContent=t;b.onclick=fn;return b};
const link=(t,h)=>{const a=document.createElement('a');a.textContent=t;a.href=h;return a};
const active=(p,k,v)=>{for(const b of p.children)b.setAttribute('aria-pressed',String(b.dataset[k]===v))};
const group=(p,f)=>{for(const b of p.children)b.onclick=()=>f(b)};
const identify=id=>cards.find(x=>x.id===id);
for(const item of cards)q('pick').add(option(item.id,item.id.toUpperCase()+'   '+item.name));
let card=identify('w003'), gain='15', mode='full', letter='D', version=0;
function set(k=card.id,g=gain,v=mode,l=letter,write=true){
 const next=identify(k);
 if(!next)return;
 const load=card!==next||g!==gain||!q('grid').childElementCount;
 card=next;gain=g;mode=v;letter=l;
 q('pick').value=card.id;
 active(q('gain'),'g',gain);
 q('focus').children[1].textContent=k[0]==='l'?'Rewards':'Play text';
 q('focus').lastElementChild.textContent=k[0]==='l'?'Slots':'Learning';
 active(q('focus'),'v',mode);
 active(q('choices'),'l',letter);
 q('tip').textContent=hints[k]||(k[0]==='w'?'Look for the action, then check both references and the last fact.':'Check the slot order, group marks and both rewards.');
 const grid=q('grid');
 grid.dataset.v=mode;
 if(load)render();
 for(const [i,b] of [...grid.children].entries())b.classList.toggle('shown',titles[i]===letter);
 if(write)history.replaceState(null,'','#'+[k,g,v,l].join('-'));
}
function render(){
 const r=++version,grid=q('grid'),pending=[];
 grid.setAttribute('aria-busy','true');
 grid.replaceChildren();
 grid.dataset.id=card.id;grid.dataset.gain=gain;
 for(const l of titles){
  const code=l==='C'?l:l+gain;
  const b=button('',()=>inspect(code));
  b.className='frame';
  b.setAttribute('aria-label','Enlarge '+card.name+', '+names[l]+(l==='C'?'':' +'+gain+'%'));
  const label=document.createElement('strong'),badge=document.createElement('b');
  badge.textContent=l==='C'?'Original':code;
  label.append(badge,' '+names[l]);
  const crop=document.createElement('span'),img=new Image();
  crop.className='crop';img.alt=card.name+' · '+names[l];
  img.width=750;img.height=1050;img.src=card.paths[code];img.dataset.option=code;
  crop.append(img);b.append(label,crop);grid.append(b);
  pending.push(img.decode());
 }
 Promise.all(pending).then(()=>{
  if(version!==r)return;
  grid.setAttribute('aria-busy','false');
  q('status').textContent=card.name+' compared at plus '+gain+' percent.';
 }).catch(()=>{
  if(version!==r)return;
  grid.replaceChildren('Image unavailable. Open index.html in the original reading-03 folder.');
  grid.setAttribute('aria-busy','false'); grid.dataset.id='missing';
 });
}
function turn(delta){set(cards[(cards.indexOf(card)+delta+cards.length)%cards.length].id)}
function inspect(c){
 const dialog=q('detail'),pane=q('zoom');
 const opening=!dialog.open;
 q('caption').textContent=card.name+' · '+(c==='C'?'Christmas':c);
 active(q('versions'),'code',c);
 const im=q('large');
 im.alt=q('caption').textContent;im.src=card.paths[c];
 if(opening){
  dialog.showModal();
  pane.scrollLeft=(750-pane.clientWidth)/2;
  const upper=card.id[0]==='l'?150:400;
  const lower=card.id[0]==='l'?450:480;
  pane.scrollTop=mode==='full'?0:mode==='play'?upper:lower;
 }
}
for(const code of ['C','D15','E15','F15','D20','E20','F20']){
 const b=button(code==='C'?'Old':code,()=>inspect(code));
 b.dataset.code=code;q('versions').append(b);
}
q('close').onclick=()=>q('detail').close();
q('detail').onclick=e=>{if(e.target===q('detail'))q('detail').close()};
q('prev').onclick=()=>turn(-1);
q('next').onclick=()=>turn(1);
q('pick').onchange=e=>set(e.target.value);
group(q('gain'),b=>set(card.id,b.dataset.g));
group(q('focus'),b=>set(card.id,gain,b.dataset.v));
for(const l of titles){
 const b=button(l==='C'?'Original':l,()=>set(card.id,gain,mode,l));
 b.dataset.l=l;q('choices').append(b);
}
for(const k of ['w003','w004','w008','l002','w011','w020','l027']){
 const n=identify(k).name;
 q('quick').append(button(n[0]+n.slice(1).toLowerCase(),()=>set(k)));
}
document.addEventListener('keydown',e=>{
 if(q('detail').open||e.altKey||e.metaKey||e.ctrlKey||e.target.tagName==='SELECT')return;
 if(e.key==='ArrowLeft'||e.key==='ArrowRight'){e.preventDefault();turn(e.key==='ArrowLeft'?-1:1)}
});
function jump(){
 const m=/^#([wl]\d{3})(?:-(15|20))?(?:-(full|play|lower))?(?:-([CDEF]))?$/.exec(location.hash);
 if(m&&identify(m[1]))set(m[1],m[2]||'15',m[3]||'full',m[4]||'D',false);
 else if(!q('grid').children.length)set(card.id,gain,mode,letter,false);
}
function table(id,headers,rows){
 const t=document.createElement('table');
 for(const [i,row] of [headers,...rows].entries()){
  const tr=t.insertRow();
  for(const [j,v] of row.entries()){
   const c=document.createElement(i&&j?'td':'th');
   c.append(v);tr.append(c);
   if(c.tagName==='TH')c.scope=i?'row':'col';
  }
 }
 q(id).append(t);
}
const abc=Object.keys(shelf.hands);
for(const t of abc){
 const a=link(t,'hands01/'+shelf.hands[t].file);
 a.setAttribute('aria-label','Open hand '+t);q('hands').append(a);
}
table('key',['Card',...abc],shelf.hands.A.cards.map(({card:k,label:n})=>[n,...abc.map(t=>{
 const value=shelf.hands[t].cards.find(x=>x.card===k).option;
 return value==='C'?'Old':value;
})]));
table('decks',['Layout','+15%','+20%'],titles.slice(1).map(l=>[l+' · '+names[l],...['15','20'].map(g=>link(l+g,shelf.decks[l+g].path))]));
window.addEventListener('hashchange',jump);
jump();
