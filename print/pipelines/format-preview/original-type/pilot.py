from lines import *
import sys
def bounds(k,higher):
 a=2 if k=='w076' else 0
 if higher:return (78,685-a,959,770+a)
 return (83,469-a//2,676,526+a)
def profile(k,higher,pr=False):
 box=bounds(k,higher);x,y,r,b=box
 im=get(k, higher);m=im.crop(box).convert('L')
 v=valleys(m);w,h=m.size
 z=[sum(v[max(0,i-2):i+3])/5 for i in range(len(v))]
 # peaks represent the baseline plus x-height region
 cores=[(lo,hi) for lo,hi in spans([t>max(z)*.255 for t in z]) if hi-lo>=4]
 centers=[(a+c-1)/2 for a,c in cores]
 splits=[min(range(int(u+3),int(t-2)),key=lambda j:v[j]+v[j-1]+2*abs(j-(u+t)/2)) for u,t in zip(centers,centers[1:])]
 ends=[[0]*w]+[seam(m,s,7 if higher else 5) for s in splits]+[[h]*w]
 pix=m.load();ans=[];dbg=[]
 for top,bot in zip(ends,ends[1:]):
  # verify the actual cost of crossing between rows rather than grazing a letter edge
  c=[min(max(pix[i,bot[i]-1],pix[j,bot[j]]) for j in range(max(0,i-1),min(w,i+2))) for i in range(w) if bot[i]!=h]
  cols=[min([pix[i,j] for j in range(top[i],bot[i])]+[255]) for i in range(w)]
  gaps=[(i+x,j+x) for i,j in spans([t>145 for t in cols]) if j-i>=(4 if higher else 3) and i and j<w]
  pts=[(i+x,j+y) for i in range(w) for j in range(top[i],bot[i]) if pix[i,j]<104]
  bbox=[min(z) for z in zip(*pts)]+[max(z)+1 for z in zip(*pts)]
  ans.append((bbox,len(gaps),min(c,default=255),sum(t<95 for t in c)))
  dbg.append([i+x for i,t in enumerate(c) if t<100])
  if pr:print(ans[-1],'touch',dbg[-1], 'gaps',gaps)
 return ans
if __name__=='__main__':
 for k in ('w003','w004','w006','w076','w002'):
  for hi in (False,True):
   print(k,hi);profile(k,hi,True)
