(async()=>{
const $=s=>document.getElementById(s)
const img=async src=>{const im=new Image();im.src=src;await im.decode();return im}
const inflate=async bytes=>new Uint8Array(await new Response(new Blob([bytes]).stream().pipeThrough(new DecompressionStream("deflate"))).arrayBuffer())
const [original,atlas,raw]=await Promise.all([img('cards/w003-1.webp'),img('types.avif'),inflate(Uint8Array.from(atob(DATA),c=>c.charCodeAt(0)))])
const atlasData=JSON.parse(new TextDecoder().decode(raw))
/*DRAW*/
const files=HASHES,sets=['Boxes','Fit','Panels'],keys=[['w004','w003','w008','l002'],['w013','w023','l019','l027'],['l002','w008','w004','w003']]
let k='w003',g=0,j=0,focus=0,group=0,loaded=-1,images=[]
const name=id=>cards.find(q=>q.id===id).name.toLowerCase().replace(/^./,x=>x.toUpperCase())
function read(){
 let [card,size,past]=location.hash.slice(1).split('-')
 k=keys[1].includes(card)||keys[0].includes(card)?card:'w003';g=+(size==='20')
 group=keys[1].includes(k)?1:past==='history'?2:0
}
function buttons(key,n,fn){
 Array.from($(key).children,(e,i)=>{e.setAttribute('aria-pressed',i===n);e.onclick=()=>{fn(i);show()}})
}
function show(){
 let old=group===2,lot=k[0]==='l',size=g?20:15,exact=loaded===group*2+g,can=exact||(!old&&k==='w003')
 let hash='#'+k+'-'+size+(old?'-history':'')
 if(location.hash!==hash)location.replace(hash)
 const tags=old?['Original','A · Classic','B · Reading','C · Inline']:['Original','D · Title band','E · Stacked','F · Columns']
 const all=old?keys[2]:[...keys[0],...keys[1]]
 $('card').replaceChildren(...all.map(id=>new Option(name(id),id)))
 $('card').value=k
 $('series').textContent=old?'Earlier study':'Current studies'
 $('prints').href='prints.html#'+k;$('study').href='lettering.html#'+k
 document.title=name(k)+' · Box studies · Hypertext'
 $('toggle').replaceChildren(...tags.map(t=>{let e=document.createElement('button');e.textContent=t.split(' ')[0];return e}))
 buttons('gain',g,i=>g=i);buttons('toggle',j,i=>j=i);buttons('view',focus,i=>focus=i)
 document.body.className=focus?'detail play':''
 const grid=$('grid');grid.replaceChildren()
 $('what').textContent=(lot?'Rewards and slot labels':'Ability heading and text')+' +'+size+'%'
 $('how').textContent=old?'Earlier comparison. Some reference gaps tightened. See the current D, E and F study.':
 ({w003:'Find “LORE four or more”. Compare the next step below the first in E and on the right in F.',w004:'Find the condition for drawing another card.',w008:'Check all three facts. Genesis uses one “they” as in the card record.',l002:'Compare the two rewards and five required types.',w013:'Which cards can you take from Sheol?',w023:'Look for what happens after the reveal.',l019:'Find the plus between the two ADJECTIVEs.',l027:'Check the pair under the last two slots.'})[k]
 $('mode').textContent=exact?'Exact images from your PDF · 750 × 1050 pixels per card':can?'Compressed screen preview · Open the PDF below for exact detail.':'Choose Hypertext-'+sets[group]+'-'+size+'.pdf from chat to see '+name(k)+'.'
 $('toggle').style.display=can?'':'none'
 if(!can)$('open').open=true
 for(let i=0;i<(can?4:0);i++){
  const source=exact?images[4*keys[group].indexOf(k)+i]:draw(i,g)
  const [y,h]=[[0,1050],lot?[170,583]:[409,180],lot?[367,624]:[548,450]][focus]
  const f=document.createElement('figure'),a=document.createElement('canvas')
  if(i===j)f.className='chosen'
  f.innerHTML='<figcaption><b>'+tags[i]+'</b>'+(i?'+'+size+'%':'Christmas')+'</figcaption>'
  a.setAttribute('aria-label',name(k)+' '+tags[i])
  a.width=source.width;a.height=h*a.width/750;a.getContext('2d').drawImage(source,0,-y*a.width/750)
  f.append(a);grid.append(f)
 }
 grid.dataset.card=k;grid.dataset.gain=size;grid.dataset.exact=exact;grid.setAttribute('aria-busy','false')
 $('current').hidden=!old
}
$('current').onclick=()=>{group=0;k='w003';show()}
$('card').onchange=e=>{k=e.target.value;if(group!==2)group=+keys[1].includes(k);show()}
onhashchange=()=>{read();show()};read();show()
/*IMPORT*/
})().catch(()=>document.getElementById('what').textContent='The comparison could not open. Reload to try again.')
