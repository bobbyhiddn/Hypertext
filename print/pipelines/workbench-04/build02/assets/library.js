'use strict';
const $ = id => document.getElementById(id);
const paths={
 info:'M22 12A10 10 0 1 1 2 12a10 10 0 1 1 20 0M12 11v6m0-10v.4',
 glass:'M17.3 10.3A7.1 7.1 0 1 1 3.1 10.3a7.1 7.1 0 1 1 14.2 0M15.3 15.3 21 21',
 library:'M3 3h6v8H3zM14 3h6v8h-6zM3 14h6v7H3zM14 14h6v7h-6z',
 x:'M5 5l14 14M5 19 19 5', left:'m14.5 5-7 7 7 7',right:'m9.5 5 7 7-7 7',
 side:'M2.5 4h7.4v16H2.5zM14 4h7.4v16H14z',
 split:'M9 5H3v14h6m6 0h6V5h-6M12 2v20',
 fit:'M3 9V4h5m8 0h5v5m0 6v5h-5m-8 0H3v-5M9 8h6v8H9z',
 corner:'M4 9V4h5m6 0h5v5m0 6v5h-5M9 20H4v-5m6-1 6-6m-4 0h4v4',
 text:'M4 6h16M4 11h16M4 16h10M4 20h13',plus:'M4 12h16M12 4v16',minus:'M4 12h16',
 scrub:'m8 7-5 5 5 5m8-10 5 5-5 5'
};
function icon(key){
 return '<svg viewBox="0 0 24 24" aria-hidden="true" stroke="currentColor" stroke-linecap="round" stroke-linejoin="round" fill="none" stroke-width="1.75"><path d="'+paths[key]+'"/></svg>';
}
document.querySelectorAll('i[data-i]').forEach(i=>i.innerHTML=icon(i.dataset.i));
const byID=new Map(cards.map(c=>[c.id,c]));
const picks=['w002','w003','w038','l002','l027','w000','l000'].map(id=>byID.get(id));
const isBack=c=>c.id.endsWith('000');
const group=c=>isBack(c)?'b':c.id[0];
const nameOf=c=>c.name.toLowerCase().replace(/\b\w/g,a=>a.toUpperCase());
const typeOf=c=>isBack(c)?'Card back':(group(c)==='l'?'Lot ':'Word ')+c.id.slice(1);
const file=(c,i)=>'cards/'+c.id+'-'+i+'.'+c.ext;
const drawer=$('drawer'),list=$('list'),query=$('query'),tabs=$('tabs');
let current=byID.get(location.hash.slice(1))||picks[0],filter='all',order=[];
function pressed(b,v){b.setAttribute('aria-pressed',String(v))}
function mark(scroll=false){
 list.querySelectorAll('[aria-current]').forEach(b=>b.removeAttribute('aria-current'));
 const b=$('item-'+current.id);
 if(b){
   b.setAttribute('aria-current','true');
   if(scroll && !$('dock').hidden) b.scrollIntoView({block:'nearest'});
 }
}
function renderList(){
 const q=query.value.trim().toLowerCase().replace(/^#/,'');
 const allowed=cards.filter(c=>{
   const fields=[c.name,c.id,typeOf(c),c.id.slice(1)].join(' ').toLowerCase();
   return (filter==='all'||filter===group(c)) && q.split(/\s+/).every(k=>fields.includes(k));
 });
 const mixed=!q&&filter==='all';
 const groups=mixed?[['Featured',picks],['More Words',allowed.filter(c=>group(c)==='w'&&!picks.includes(c))],['More Lots',allowed.filter(c=>group(c)==='l'&&!picks.includes(c))]]
 :[[q?'Search results':({w:'Words',l:'Lots',b:'Card backs'})[filter],allowed]];
 order=groups.flatMap(g=>g[1]);
 $('total').textContent=order.length;
 [...tabs.children].forEach(b=>pressed(b,b.dataset.filter===filter));
 const frag=document.createDocumentFragment();
 for(const [title,items] of groups){
   if(!items.length)continue;
   const label=document.createElement('h3');
   label.textContent=title;label.className='groupName';frag.append(label);
   for(const c of items){
     const b=document.createElement('button'),img=new Image(),s=document.createElement('span'),sub=document.createElement('small'),chev=document.createElement('i');
     b.className='entry';b.id='item-'+c.id;b.dataset.key=c.id;
     img.width=33;img.height=46;img.alt='';img.loading='lazy';img.decoding='async';img.src=file(c,1);
     s.textContent=nameOf(c);sub.textContent=typeOf(c);
     s.append(sub);chev.innerHTML=icon('right');b.append(img,s,chev);frag.append(b);
   }
 }
 list.replaceChildren(frag);
 if(!order.length)list.innerHTML='<div id="empty">No cards match.<button id="clear">Show all cards</button></div>';
 list.scrollTop=0;mark();
 for(const b of [$('next'),$('prev')]) b.disabled=order.length===0||order.length===1&&order[0]===current;
}
function choose(c,fromList=false,view='fit'){
 if(!c)return;
 if(drawer.open)drawer.close();
 if($('info').open)$('info').close();
 current=c;
 if(fromList&&!order.includes(c)){filter='all';query.value='';renderList()}
 mark(true);
 $('title').textContent=nameOf(c);
 $('sub').textContent=typeOf(c);
 document.title=nameOf(c)+' · Hypertext card comparison';
 if(location.hash!=='#'+c.id){
   try{location.replace('#'+c.id)}catch{}
 }
 loadPair(c,view);
 for(const b of [$('next'),$('prev')]) b.disabled=order.length===0||order.length===1&&order[0]===current;
}
function step(d){
 if(!order.length)return;
 const i=order.indexOf(current);
 choose(order[i===-1?(d>0?0:order.length-1):(i+d+order.length)%order.length]);
}
list.onclick=e=>{
 const b=e.target.closest('button');
 if(b?.id==='clear'){filter='all';query.value='';renderList();query.focus()}
 else if(b?.dataset.key)choose(byID.get(b.dataset.key),true);
};
tabs.onclick=e=>{if(e.target.dataset.filter){filter=e.target.dataset.filter;query.value='';renderList()}};
query.oninput=()=>{if(query.value)filter='all';renderList()};
query.onkeydown=e=>{if(e.key==='Enter'&&order.length)choose(order[0],true)};
$('prev').onclick=()=>step(-1);$('next').onclick=()=>step(1);
const compact=matchMedia('(max-width:900px)');
function browse(search=false){
 if(compact.matches&&!drawer.open){
   drawer.append($('library'));drawer.showModal();$('dismiss').focus();mark(true);
 }
 if(search){query.focus();query.select()}
}
$('browse').onclick=()=>browse();
$('dismiss').onclick=()=>drawer.close();
drawer.onclose=()=>$('dock').append($('library'));
compact.onchange=()=>{if(!compact.matches&&drawer.open)drawer.close()};
$('openInfo').onclick=()=>$('info').showModal();
$('closeInfo').onclick=()=>$('info').close();
for(const d of [drawer,$('info')])d.addEventListener('click',e=>{
 if(e.target!==d)return;
 const r=d.getBoundingClientRect();
 if(e.clientX<r.left||e.clientX>r.right||e.clientY<r.top||e.clientY>r.bottom)d.close();
});
$('info').onclick=e=>{
 const id=e.target.dataset.demo;
 if(id)choose(byID.get(id),true,id==='w002'?'fit':id==='w038'?'top':'text');
};
window.addEventListener('hashchange',()=>{
 const c=byID.get(location.hash.slice(1));
 if(c&&c!==current)choose(c,true);
});
