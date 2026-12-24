from survey import *
from statistics import mean
def valleys(img):
 w,h=img.size
 def counts(i):
  row=img.crop((0,i,w,i+1)).histogram()
  return sum(row[:112])
 vals=[counts(i) for i in range(h)]
 return vals
# A line boundary follows the parchment channel between an ascender and a descender.
def seam(img,y,span=4):
 x0,y0,X,Y=0,max(1,y-span),img.width,min(img.height-1,y+span+1)
 px=img.load()
 paths=[]
 for x in range(X):
  col={}
  for j in range(y0,Y):
   v=min(px[x,j-1],px[x,j])
   cost=max(0,162-v)**2+3*(j-y)**2
   if x:prev,t=min((z+10*abs(j-t),t) for t,(z,_) in paths[-1].items() if abs(j-t)<=1)
   else:prev,t=0,None
   col[j]=(prev+cost,t)
  paths.append(col)
 j=min(paths[-1],key=lambda j:paths[-1][j][0]);a=[]
 for x in reversed(range(X)):
  a.append(j);j=paths[x][j][1]
 a.reverse()
 return a
def scan(k,pr=False):
 im=get(k)
 x,y,r,b=83,469,676,527
 if k=='w076':y-=1;b+=1
 m=im.crop((x,y,r,b)).convert('L')
 v=valleys(m)
 # Identify the high density lower cases, independent of the number of lines.
 z=[sum(v[max(0,i-2):i+3])/5 for i in range(len(v))]
 cores=[(lo,hi) for lo,hi in spans([t>max(z)*.30 for t in z]) if hi-lo>=4]
 if pr:print(k,'cores',cores,'height profile',v)
 centers=[(a+c-1)/2 for a,c in cores]
 splits=[min(range(int(u+3),int(t-2)),key=lambda j:v[j]+v[j-1]+2*abs(j-(u+t)/2)) for u,t in zip(centers,centers[1:])]
 ends=[[0]*m.width]+[seam(m,s) for s in splits]+[[m.height]*m.width]
 pix=m.load(); info=[]
 for top,bot in zip(ends,ends[1:]):
  edges=[min([pix[i,j] for j in (top[i]-1,top[i],bot[i]-1,bot[i]) if 0<=j<m.height]) for i in range(m.width)]
  cols=[min(pix[i,j] for j in range(top[i],bot[i])) for i in range(m.width)]
  gaps=[(i+x,j+x) for i,j in spans([t>145 for t in cols]) if j-i>=3 and i and j<m.width]
  pts=[(i+x,j+y) for i in range(m.width) for j in range(top[i],bot[i]) if pix[i,j]<125]
  bbox=[min(z) for z in zip(*pts)]+[max(z)+1 for z in zip(*pts)]
  info.append((bbox,len(gaps),min(edges),sum(t<96 for t in edges)))
  if pr:print(info[-1],gaps)
 return info,ends
if __name__=='__main__':
 for k in ('w003','w004'):
  print(content(k),len(content(k).split()));scan(k,True)
 for k in ('l002','l027'):
  im=get(k)
  for a,b in [(218,274),(274,320)]:
   m=im.crop((126,a,628,b)).convert('L').point(lambda a:255*(a>110))
   print(k,m.getbbox(),[(u+126,v+126) for u,v in spans([not i for i in m.getprojection()[0]]) if v-u>=5])
