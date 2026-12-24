from units import *
from verses import take
def spans(k,show=False):
 im=original(k)[0]
 tags=[]
 for code,reg in [('ot-label',(405,787,630,820)),('ot',(73,820,964,904)),('nt-label',(405,918,630,952)),('nt',(73,952,964,1033))]:
  a,t,r,b=reg
  m=take(im,reg,145)
  bb=translate(m.getbbox(),a,t);l,y,u,e=bb
  # Evaluate full components over a wider band before fixing any window.
  wide=a-2,t-3,r+2,b+2
  items=sorted((h,len(q)) for h,q in components(im,wide,145)
    if any(im.getpixel(p)[0]<90 for p in q) and h[1]<e and h[3]>y)
  if not items:raise ValueError((k,code))
  ink=[min(q[0][0] for q in items),min(q[0][1] for q in items),max(q[0][2] for q in items),max(q[0][3] for q in items)]
  raw=boxof(im,reg,145)
  if show and (raw!=bb or ink!=bb or min(l-a,y-t,r-u,b-e)<1):print(k,code,bb,raw if raw!=bb else '-',ink if ink!=bb else '-')
  tags.append(bb)
 return tags
if __name__=='__main__':
 for k in simple+more+joins:
  if k not in joins:
   try:h,ts,_,_=compose(k)
   except Exception as e:print('units',k,e)
  z=spans(k,True)
  if k in simple:print(k,z)
