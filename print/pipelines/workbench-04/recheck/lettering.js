'use strict'
const el=id=>document.getElementById(id), qa=s=>Array.from(document.querySelectorAll(s))
const list=cards.filter(c=>!c.id.endsWith('000')), names=list.map(c=>c.name.toLowerCase().replace(/\b\w/g,x=>x.toUpperCase()))
const title=['Christmas','+15%','+20%']
const terms={joined:['Lines touch','Strokes connect across lines in the Christmas print. The intact ability runs past the frame at both sizes.'],
height:['Too tall','The reflow needs more vertical space than the free gaps allow. The full block shows the overflow.'],
uncertain:['Check line breaks','The scan did not find a safe gap across the lines. The full strip shows the target size. A fit is unconfirmed.'],
diagram:['Diagram too wide','The enlarged sequence crosses the frame. The symbols and their order stay together for this measurement.'],
symbols:['Check symbols','Check the separator between the adjacent ADJECTIVE slots in the original before accepting either layout.'],
ribbon:['Tight ribbon','The reward lines need more clearance.'],spacing:['Check spaces','The complete run is shown at the requested scale.']}
let data,atlas,selected=0,active=0,play=false,ticket=0
const loadImage=async path=>{let im=new Image();im.src=path;await im.decode();return im}
function fail(e){el('alert').textContent='Could not open the print comparison. Reload the page to try again.';el('result').textContent='Comparison unavailable';console.error(e)}
function mode(){
 document.body.classList.toggle('play',play)
 el('whole').setAttribute('aria-pressed',!play)
 el('ink').setAttribute('aria-pressed',play)
 qa('#sizes button').forEach((b,i)=>b.setAttribute('aria-pressed',i===active))
 qa('figure').forEach((f,i)=>f.classList.toggle('chosen',i===active))
}
function draw(canvas,im,id,ops,n){
 const lot=id.startsWith('l'),y0=play?(lot?186:401):0,h=play?(lot?570:160):1050
 canvas.height=h*2
 const c=canvas.getContext('2d',{alpha:false}),s=im.naturalWidth/750
 c.setTransform(2,0,0,2,0,-2*y0)
 c.imageSmoothingEnabled=true;c.imageSmoothingQuality='high'
 c.drawImage(im,0,0,750,1050)
 const m=Number(id.slice(1))-1,ax=m%6*596,ay=Math.floor(m/6)*82
 if(!lot)c.drawImage(atlas,ax,ay,596,82,82,448,596,82)
 for(let [a,b,r,t,x,y,w,d] of ops){
   c.save();c.beginPath();c.rect(x,y,w,d);c.clip()
   if(!lot&&a>=82&&b>=448&&r<=678&&t<=530)c.drawImage(atlas,ax+a-82,ay+b-448,r-a,t-b,x,y,w,d)
   else c.drawImage(im,a*s,b*s,(r-a)*s,(t-b)*s,x,y,w,d)
   c.restore()
 }
 canvas.setAttribute('aria-label',names[selected]+' · '+title[n]+(play?' · Play text':' · Full card'))
}
async function show(){
 const turn=++ticket
 const grid=el('triptych');grid.setAttribute('aria-busy',true)
 let id=location.hash.slice(1)
 selected=list.findIndex(c=>c.id===id);if(selected<0)selected=list.findIndex(c=>c.id==='w003')
 const item=list[selected];id=item.id
 const variants=data[id], lot=id.startsWith('l')
 el('card').value=id
 el('kind').textContent=(lot?'Lot ':'Word ')+id.slice(1)
 el('prints').href='prints.html#'+id
 document.body.classList.toggle('lot',lot)
 document.title=names[selected]+' · Original lettering · Hypertext'
 qa('[data-example]').forEach(b=>b.setAttribute('aria-pressed',b.dataset.example===id))
 let im=await loadImage('cards/'+id+'-1.'+item.ext)
 if(ticket!==turn)return
 const [a,b]=variants.map(v=>v[0])
 qa('figure').forEach((fig,i)=>{
   let z=i?variants[i-1]:null,s=fig.querySelector('span')
   if(z){s.textContent=z[0]?terms[z[0]][0]:'Within frame';s.dataset.status=z[0]?'review':'fit'}
   draw(fig.querySelector('canvas'),im,id,z?z[2]:[],i)
 })
 const reason=a||b
 el('result').textContent=reason?(a?'Both sizes need work':'Only +15% clears this layout'):'Both sizes clear the layout'
 el('detail').textContent=reason?terms[reason][1]:(lot?'The reward and the number occupy separate lines. Check each slot against the original.':'The ability stays centered. Blank spaces between sections make room for the extra height.')
 let measures=variants[0][1], mm=(h,i)=>(h*[1,1.15,1.2][i]*25.4/300).toFixed(2)+' mm'
 el('measure').textContent=lot?'Estimated chapter capitals':'Estimated lowercase height'
 el('values').replaceChildren(...title.map((name,i)=>{let span=document.createElement('span'),l=document.createElement('i');l.textContent=name;span.append(l,mm(measures[0][1],i));return span}))
 el('more').replaceChildren(...measures.slice(1).map(([s,h])=>{let p=document.createElement('p');p.textContent=s+'   ·   '+[0,1,2].map(i=>mm(h,i)).join('   /   ');return p}))
 grid.dataset.card=id;grid.setAttribute('aria-busy','false')
}
async function init(){
 const raw=Uint8Array.from(atob(packed),c=>c.charCodeAt(0))
 const stream=new Blob([raw]).stream().pipeThrough(new DecompressionStream('deflate'))
 data=await new Response(stream).json();atlas=await loadImage('letters.avif')
 if(list.length!==120||list.some(c=>!data[c.id]))throw Error('Incomplete comparison')
 list.forEach((c,i)=>el('card').add(new Option(names[i],c.id)))
 const counts=[0,1].map(i=>list.filter(c=>!data[c.id][i][0]).length)
 el('tallies').textContent=counts[0]+' of 120 cleared the layout at +15%. '+counts[1]+' cleared it at +20%. The rest include uncertain breaks. The study still needs a paper reading.'
 el('card').onchange=e=>location.hash=e.target.value
 el('next').onclick=()=>location.hash=list[(selected+1)%list.length].id
 el('prev').onclick=()=>location.hash=list[(selected+list.length-1)%list.length].id
 qa('[data-example]').forEach(b=>b.onclick=()=>location.hash=b.dataset.example)
 qa('#sizes button').forEach((b,i)=>b.onclick=()=>{active=i;mode()})
 for(let id of ['whole','ink'])el(id).onclick=()=>{play=id==='ink';mode();show().catch(fail)}
 window.onhashchange=()=>show().catch(fail)
 mode();await show()
}
init().catch(fail)
