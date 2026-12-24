const files=HASHES
$("file").onchange=async e=>{
 const msg=$("message")
 try{
   const file=e.target.files[0];if(!file)return
   const gi=files.findIndex(([size])=>size===file.size)
   if(gi<0)throw Error()
   msg.textContent='Checking the proof…'
   const buffer=await file.arrayBuffer(),saved=files[gi][1]
   const hash=await crypto.subtle.digest("SHA-256",buffer)
   if([...new Uint8Array(hash)].map(x=>x.toString(16).padStart(2,'0')).join('')!==saved)throw Error()
   const data=new Uint8Array(buffer),chars=new TextDecoder("latin1").decode(buffer)
   const images=[]
   for(const m of chars.matchAll(/\/Length (\d+) \/Subtype \/Image\s+\/Type \/XObject \/Width 750\s*>>\s*stream\n/g)){
     const begin=m.index+m[0].length,last=begin+Number(m[1])-2
     let bytes=new Uint8Array(2400000),w=0,v=0,n=0
     function add(count){for(let j=0;j<count;j++)bytes[w++]=v>>>(24-j*8);v=0;n=0}
     for(let i=begin;i<last;i++){
        const b=data[i]
        if(b===122){add(4);continue}
        v=v*85+b-33
        if(++n===5)add(4)
     }
     if(n){const r=n-1;while(n++<5)v=v*85+84;add(r)}
     const rgb=await inflate(bytes.subarray(0,w))
     if(rgb.length!==2362500)throw Error()
     const c=document.createElement('canvas');c.width=750;c.height=1050
     const ctx=c.getContext('2d',{alpha:false}),pix=ctx.createImageData(750,1050)
     for(let i=0,j=0;i<rgb.length;){pix.data[j++]=rgb[i++];pix.data[j++]=rgb[i++];pix.data[j++]=rgb[i++];pix.data[j++]=255}
     ctx.putImageData(pix,0,0);images.push(c)
   }
   if(images.length!==16)throw Error()
   pdfs[gi]=images;g=gi;await show()
   msg.textContent='Verified 16 print images at +'+(g?20:15)+'%.'
 }catch{msg.textContent='Choose an unchanged Hypertext-Panels-15 or -20 PDF from the chat.'}
 finally{e.target.value=""}
}
