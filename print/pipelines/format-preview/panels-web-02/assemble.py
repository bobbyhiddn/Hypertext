from layout import *
from pixels import base,src,dest,digest,verify0,orig,read,require
import base64,zlib,json,shutil,subprocess,re
def decoder():
 body=(src/'original_import.js').read_text()
 head=body[body.index('$("file")'):body.index('   pdfs[gi]')]
 head=head.replace('const images=[]','const next=[]').replace('images.push(c)','next.push(c)').replace('images.length','next.length')
 return head.replace(' try{',' e.target.disabled=true;try{')+"""
   images=files[gi][2].map(i=>next[i]);loaded=gi;g=gi%2;group=gi>>1
   if(!keys[group].includes(k))k=keys[group][0]
   show();msg.textContent='Verified all 16 images · '+sets[group]+' +'+(g?20:15)+'%.'
 }catch{msg.textContent='Choose an unchanged Boxes, Fit or Panels proof from chat.'}
 finally{e.target.value='';e.target.disabled=false}
}
"""
def digests():
 from pixels import T,B,D
 out=[]
 for root,folder,slug in [(B,'print03','Boxes'),(D,'pages01','Fit'),(T,'paper01','Panels')]:
  for g in (15,20):
   path=root/folder/f'Hypertext-{slug}-{g}.pdf'
   data=path.read_bytes()
   require(digest(path)==read(root/'verification.json')['pdf'][path.name]['sha256'])
   ordered=[z['sha'] for z in read(path.with_name('index-'+str(g)+'.json'))]
   items=[]
   for hit in re.finditer(rb'/Length (\d+) /Subtype /Image\s+/Type /XObject /Width 750\s*>>\s*stream\n',data):
    blob=data[hit.end():hit.end()+int(hit[1])]
    rgb=zlib.decompress(base64.a85decode(blob,adobe=True))
    require(len(rgb)==2362500)
    items.append(hashlib.sha256(rgb).hexdigest())
   require(sorted(items)==sorted(ordered) and len(items)==len(set(items))==16,path,len(items))
   out.append([len(data),digest(path),[items.index(u) for u in ordered]])
 return out
def build():
 verify0(orig)
 if not dest.exists():shutil.copytree(orig,dest)
 files=digests()
 atlas,data=table(['w003'],.93)
 code=(src/'app.js').read_text().replace('/*DRAW*/',(src/'draw.js').read_text()).replace('/*IMPORT*/',decoder())
 code=code.replace('HASHES',json.dumps(files)).replace('DATA',json.dumps(data))
 mini=subprocess.check_output(['terser','--compress','--mangle'],input=code.encode())
 (dest/'panels.js').write_bytes(mini)
 (dest/'panels.html').write_text(re.sub(r'>\s+<','><',(src/'panels.html').read_text()).strip())
 for q in range(48,28,-1):
  atlas.save(dest/'types.avif',quality=q,speed=4,max_threads=2)
  n,b=verify0(dest)
  if b<=8388608:break
 print(n,b,'free',8388608-b,'q',q,[(f,(dest/f).stat().st_size) for f in ['types.avif','panels.js','panels.html']])
 require(n==261 and b<=8388608 and q>=32)
if __name__=='__main__':build()
