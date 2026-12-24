"""Whole-line translation tests with the same contrast and clearance controls."""
from plate03 import *
def hunt():
 k='w021'
 im,bg,layout,rec,fields,meta=position(k);old=c.cropprint(c.print_fit(im))
 prefix=next(f['role'].rsplit('.',1)[0]+'.' for z,f in fields if v.ht(z)<8)
 j=int(prefix.split('.')[1])
 print(prefix,meta['lines'][0],[(q['role'],q['dst']) for z,q in fields if q['role'].startswith(prefix)])
 accepted=[]
 for dy in (0,1,-1,2,-2,3,-3,4,-4):
  for dx in (0,-1,1,2,-2,3,-3,4,-4):
   ff=[(z,dict(q,dst=c.translate(q['dst'],dx,dy)) if q['role'].startswith(prefix)else q)for z,q in fields]
   bb=meta['lines'][0]['rows'];t=bb[j];bb[j]=c.translate(t,dx,dy)
   wrong=proof_air(k,meta,[z for _,z in ff])[0];bb[j]=t
   if wrong:continue
   x,y,r,b=c.translate(t,dx,dy)
   if r>RIGHT or x<PANE or (b>QA and x<TURN):continue
   ink,guard,parts=layers(k,im,bg,layout,ff,meta)
   test=h.light(bg,parts,{tag:100 for tag,*_ in parts})
   test.paste(ink,(0,0),guard)
   tr=c.cropprint(c.print_fit(test))
   rows=[c.measure(im,old,test,tr,q)for z,q in ff if q['role'].startswith(prefix)]
   if not c.issues(rows):accepted.append([dx,dy,[z['print']for z in rows]])
  if accepted:break
 print(accepted[:4]);write(D/'brother-test.json',accepted)
if __name__=='__main__':hunt()
