(async()=>{
const $=s=>document.getElementById(s),group=(id,i,fn)=>Array.from($(id).children,(b,j)=>{
 b.setAttribute("aria-pressed",i===j);b.onclick=()=>{fn(j);show()}
}),img=async path=>{let im=new Image();im.src=path;await im.decode();return im}
const inflate=async bytes=>new Uint8Array(await new Response(new Blob([bytes]).stream().pipeThrough(new DecompressionStream("deflate"))).arrayBuffer())
const [atlas,raw]=await Promise.all([img("types.avif"),inflate(Uint8Array.from(atob(DATA),c=>c.charCodeAt(0)))])
const [tiles,marks,regions,knots]=JSON.parse(new TextDecoder().decode(raw))
function draw(im,k,z){
 const canvas=document.createElement("canvas");canvas.width=1500;canvas.height=2100
 const c=canvas.getContext("2d",{alpha:false}),r=im.naturalWidth/750
 c.imageSmoothingQuality="high";c.drawImage(im,0,0,1500,2100)
 if(z<0)return canvas
 const X=689/1024,Y=1034/1536
 c.setTransform(2*X,0,0,2*Y,62,16)
 function copy(a,t,w,h,x,y,W,H){
   c.drawImage(im,(31+a*X)*r,(8+t*Y)*r,w*X*r,h*Y*r,x,y,W,H)
 }
 function path(i,top){
   const row=knots[i]||[[111,top?1211:1410]]
   let p=[]
   for(let j=0;j<row.length;j++){
     const [x,y]=row[j]
     p.push([x,y],[row[j+1]?.[0]||919,y])
   }
   return top?p:p.reverse()
 }
 for(let op of regions[k][z]){
    if(op[0]!=="line")copy(...op)
    else{
       const [,i,x,y,lo,hi]=op
       c.save();c.translate(x,y);c.beginPath()
       for(let [u,v] of [...path(i-1,true),...path(i,false)])c.lineTo(u,v)
       c.closePath();c.clip()
       copy(111,lo-7,808,hi-lo+14,111,lo-7,808,hi-lo+14)
       c.restore()
    }
 }
 if(tiles[k]){
    c.globalCompositeOperation='darken'
    const s=z<3?1.15:1.2
    marks[k][z].forEach(([x,y],j)=>{
       const [l,t,w,h,W,H]=tiles[k][j]
       c.drawImage(atlas,l,t,w,h,x/2-5*s,y/2-5*s,W*s,H*s)
    })
 }
 return canvas
}
let g=0,focus=0,select=0,time=0,pdfs={}
const keys=['l002','w008','w004','w003']
function read(){let [k,s]=location.hash.slice(1).split("-");$("card").value=keys.includes(k)?k:"w003";g=Number(s==="20")}
async function show(){
 const epoch=++time,k=$("card").value,lot=k[0]==="l",obj=cards.find(c=>c.id===k),size=g?20:15
 const hash="#"+k+"-"+size
 if(location.hash!==hash)location.replace(hash)
 $("grid").setAttribute("aria-busy","true")
 const im=pdfs[g]?null:await img("cards/"+k+"-1."+obj.ext)
 if(epoch!==time)return
 group("gain",g,i=>g=i);group("toggle",select,i=>select=i)
 group("view",focus,i=>focus=i)
 $("prints").href="prints.html#"+k;$("study").href="lettering.html#"+k
 document.body.className=focus?"detail play":""
 $("what").textContent=(lot?"Rewards and slot names":"Ability heading and text")+" +"+size+"%"
 $("how").textContent=lot?"Compare five icons and four joins. The context keeps its original size.":"Three facts per Word. These first layouts tighten some gaps between learning fields. Stone removes a repeated “they” in Genesis."
 $("mode").textContent=(im?"Compressed screen reconstruction":"Exact PDF images")+" · Compare spacing at equal scale. No layout has been chosen."
 $("grid").replaceChildren()
 for(let j=0;j<4;j++){
    const tile=im?draw(im,k,j?3*g+j-1:-1):pdfs[g][keys.indexOf(k)*4+j]
    const [y,h]=[[0,1050],lot?[181,565]:[413,175],lot?[689,293]:[510,490]][focus]
    const fig=document.createElement('figure'),can=document.createElement('canvas')
    const title=['Original','A · Classic','B · Reading','C · Inline'][j]
    const note=(lot?['Christmas','Centered','Left edge','Aligned values']:['Christmas','Centered','Left edge','Inline heading'])[j]
    fig.innerHTML='<figcaption><b>'+title+'</b>'+note+'</figcaption>'
    if(j===select)fig.className="chosen"
    const r=tile.width/750
    can.width=tile.width;can.height=h*r
    can.getContext("2d").drawImage(tile,0,-y*r)
    can.setAttribute("aria-label",obj.name+" "+title)
    fig.append(can);$("grid").append(fig)
 }
 $("grid").dataset.card=k;$("grid").dataset.gain=size
 $("grid").setAttribute("aria-busy","false")
}
$("card").onchange=show
onhashchange=()=>{read();show()};read();await show()
/*IMPORT*/
})().catch(()=>document.getElementById('mode').textContent='Unable to open the study. Please reload.')
