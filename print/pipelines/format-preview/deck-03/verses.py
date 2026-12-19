"""Classify existing source line envelopes. Read a quote in one piece including overshoots."""
from stock import *
from collections import Counter
def take(im,w,cut=125):
 cr=im.crop(w)
 # Cool dark text. Isolate warm metallic edge reflections as in the body census.
 rgb=cr.tobytes()
 raw=Image.frombytes('L',cr.size,bytes(255 if r<cut and (r<94 or r-b<=82) else 0 for r,b in zip(rgb[0::3],rgb[2::3])))
 return raw
def boxes(k):
 im=original(k)[0]
 q={}
 for name,w in [('ot_label',[405,787,630,820]),('nt_label',[405,920,630,951]),('ot_body',[75,820,962,901]),('nt_body',[75,951,962,1028])]:
  m=take(im,w)
  bb=translate(m.getbbox(),*w[:2]);q[name]=bb
 return q
def room(k):
 im=original(k)[0];q=boxes(k);stats=[]
 for p in ['ot','nt']:
  head,body=q[p+'_label'],q[p+'_body']
  nl,nt,nr,nb=head;l,t,r,b=body
  air=t-nb
  m=take(im,body)
  candidates=[]
  # Existing clear space on either line may hold a complete heading.
  for y in range(t,b-(nb-nt)+1):
   hi=y+nb-nt
   region=m.crop((0,max(0,y-t-air),r-l,min(b-t,hi-t+air)))
   if not region.getbbox():continue
   left,_,right,_=region.getbbox()
   for side,span in [('L',left),('R',r-l-right)]:
    candidates.append((span+886-(r-l)-(nr-nl)-air,side,y))
  stats.append((b-t,r-l,air,max(candidates) if candidates else None))
 return q,stats
if __name__=='__main__':
 groups=Counter()
 for k in words:
  q,z=room(k)
  if any(t[3] is None or t[3][0]<0 for t in z) or k in ('w013','w023') or any(t[2]<4 for t in z):print(k,q,z)
  groups[tuple(bool(t[3] and t[3][0]>=0) for t in z)]+=1
 print(groups)
