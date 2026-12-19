function draw(j,g){
 const can=document.createElement("canvas");can.width=1500;can.height=2100
 const c=can.getContext("2d",{alpha:false}),s=1.15+.05*g
 c.imageSmoothingQuality="high"
 c.drawImage(original,0,0,1500,2100)
 if(!j)return can
 c.setTransform(2*689/1024,0,0,2*1034/1536,62,16)
 const paper="#fff2d2",ink="#674327",gold="#be893e",cream="#ffeac2"
 function rect(a,b,x,y,color){c.fillStyle=color;c.fillRect(a,b,x-a,y-b)}
 function frame(l,t,r,b,color=paper,cut=8){
  ;[ink,ink,"#f3cf88",gold,color].forEach((col,i)=>{
    const h=cut-Math.floor(i/2)
    c.fillStyle=col;c.beginPath()
    for(const [a,u] of [[l+h,t],[r-h,t],[r,t+h],[r,b-h],[r-h,b],[l+h,b],[l,b-h],[l,t+h]])c.lineTo(a,u)
    c.closePath();c.fill();++l;++t;--r;--b
  })
 }
 function rule(l,r,y){
  rect(l,y,r,y+2,"#855529")
  for(const x of [l,r]){c.beginPath();c.moveTo(x-4,y);c.lineTo(x,y-4);c.lineTo(x+4,y);c.lineTo(x,y+4);c.fill()}
 }
 rect(52,635,981,1026,"#ffedc5")
 if(j===1){
  frame(57,635,979,835);rect(65,641,971,676,"#ffe8ba")
  frame(57,838,979,1024);rect(63,843,973,885,"#fff6dd");rect(63,886,973,888,gold);rect(518,844,520,1018,gold)
 }else{
  if(j===2){frame(57,635,979,732);frame(57,734,979,835,cream)}
  else{frame(57,635,516,835);frame(520,635,979,835,cream)}
  for(const l of [57,520]){
   frame(l,838,l+459,1024,j===2&&l>60?cream:paper,j===3?14:8)
   if(j===2)rule(l+18,l+441,887);else rect(l+12,887,l+447,889,gold)
  }
 }
 const [words,marks,verses,rows]=atlasData.w003,ps=marks[3*g+j-1],a=ps[0][0]/2,b=ps[0][1]/2,
 w=(words[0][4]-10)*s,h=(words[0][5]-10)*s
 if(j===2)frame(a-9,b-4,a+w+9,b+h+4,"#f8d99d",5)
 else {rule(83,a-15,b+h/2);rule(a+w+15,j===1?954:500,b+h/2)}
 c.globalCompositeOperation="darken"
 function stamp([l,t,r,b,W,H],x,y,scale){c.drawImage(atlas,l,t,r,b,x,y,scale*W,scale*H)}
 ps.forEach(([a,b],n)=>stamp(words[n],a/2-5*s,b/2-5*s,s))
 rows[j-1].forEach(([x,y],n)=>stamp(verses[n],x-2,y-2,1))
 return can
}
