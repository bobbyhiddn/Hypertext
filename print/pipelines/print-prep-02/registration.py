from render import *
def probe():
 k='w021';im,bg,layout,rec,fields,meta=position(k)
 old=c.cropprint(c.print_fit(im));valid=[]
 for dy in [0,1,-1,2,-2,3,-3]:
  for dx in [0,1,-1,2]:
   runs=[(a,dict(r,dst=c.translate(r['dst'],dx,dy)) if r['role'].startswith('v1.3.') else r) for a,r in fields]
   ink,guard,parts=layers(k,im,bg,layout,runs,meta)
   target=h.light(bg,parts,{tag:100 for tag,*_ in parts});target.paste(ink,(0,0),guard)
   tr=c.cropprint(c.print_fit(target))
   z=[c.measure(im,old,target,tr,r) for a,r in runs if r['role'].startswith('v1.3.')]
   if not c.issues(z):valid.append([dx,dy,[m['print'] for m in z[2:5]]])
 print('valid',valid[:5])
if __name__=='__main__':probe()
