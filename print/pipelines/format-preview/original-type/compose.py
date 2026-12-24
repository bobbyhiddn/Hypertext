"""In-memory measurement drawings. Coordinates in 1/300 inches on Christmas trim."""
from lotprobe import ribbon
from census import *
from math import ceil
stats=json.loads((out/'census.json').read_text())
def width(b):return b[2]-b[0]
def height(b):return b[3]-b[1]
def center(b):return (b[0]+b[2])/2
def ink(im,b,t=114,bright=False):
 x,y,X,Y=b
 m=im.crop(b).convert('L').point(lambda a:255*int(a>t if bright else a<t))
 if not m.getbbox():raise ValueError(('empty',b))
 a,c,e,d=m.getbbox()
 return [x+a,y+c,x+e,y+d]
def grow(b,n=1):
 x,y,r,s=b
 return [x-n,y-n,r+n,s+n]
def crop(b,x,y,f=1):
 return [*b,x,y,width(b)*f,height(b)*f]
def centered(b,x,y,f):
 return crop(b,x-width(b)*f/2,y,f)
def copy(b,x,y,w,h):
 return [*b,x,y,w,h]
def spare(im):
 # Whole horizontal slices, including the left and right of the content. No art or lettering.
 options=[]
 for a,b,save in [(138,165,8),(359,374,6),(389,397,5),(429,440,7),(557,614,6),(646,702,6),(979,990,7)]:
  l,r=(79,677) if 550<a<710 else (61,696)
  blank=[not z for z in dark(im.crop((l,a,r,b)),137).getprojection()[1]]
  for i,j in spans(blank):
   if j-i>save:options.append([a+i,a+j,j-i-save,0])
 return options
def gaps(im,b):
 x,y,r,s=b
 p=dark(im.crop(b),148).getprojection()[0]
 return [(x+i,x+j) for i,j in spans([not a for a in p]) if i>0 and j<len(p) and j-i>=4]
def split_run(im,b):
 # Run is continuous except at a verified gap. Prefer larger word spaces.
 x,y,r,s=b
 return [(i+(j-i)//2,j-i) for i,j in gaps(im,b)]
def lines_of(im,k):
 # Never separate outlines crossing two rows. Retain intact ink from the print.
 d=2 if k=='w076' else 0
 a,b=469-d//2,525-d
 box=[83,a,677,b]
 m=im.crop(box).convert('L')
 v=valleys(m)
 z=[sum(v[max(0,i-1):i+2])/3 for i in range(len(v))]
 bands=[(u+a,w+a) for u,w in spans([t>max(z)*.25 for t in z]) if w-u>=4]
 full=[83,a,677,529-d]
 if stats[k]['overlap']:return full,[],'joined'
 if min(im.crop((86,b,673,b+1)).convert('L').getextrema())<94:return full,[],'uncertain'
 # A common, genuinely clear strip across the line is required to split.
 mid=[]
 for (_,u),(w,_) in zip(bands,bands[1:]):
  choices=[]
  for y in range(u-2,w+2):
   m0=im.crop((83,y,677,y+1)).convert('L').getextrema()[0]
   if m0>=128:choices.append((m0,-abs((u+w)/2-y),y))
  if not choices:return full,[],'joined' if stats[k]['overlap'] else 'uncertain'
  mid.append(max(choices)[2])
 if stats[k]['overlap']:return full,[],'joined'
 if len(bands) not in (2,3):return full,[],'uncertain'
 rows=[ink(im,[83,u,677,w],119) for u,w in zip([a]+mid,mid+[b])]
 if any(height(t)>27 or height(t)<10 for t in rows):return full,[],'uncertain'
 return full,rows,''
def reflow(im,rows,f):
 # One continuous strip per source line between line breaks. No change to tracking.
 # Find a balanced sequence of centered lines by dynamic programming.
 pieces=[]
 for n,line in enumerate(rows):
  x,y,r,s=line
  cuts=[(x,0)]+split_run(im,line)+[(r,0)]
  for (l,_),(h,q) in zip(cuts,cuts[1:]):
   try:ib=ink(im,[l,y,h,s],125)
   except ValueError:return []
   pieces.append((n,[ib[0],y,ib[2],s],q))
 @lru_cache(None)
 def best(i):
  if i==len(pieces):return (0,0,[])
  p=None;runs=[]
  for j in range(i,len(pieces)):
   n,b,q=pieces[j]
   if i==j or n!=pieces[j-1][0]:runs.append(b[:])
   else:runs[-1][2]=b[2]
   W=(sum(map(width,runs))+5*(len(runs)-1))*f
   if W>592:break
   tail=best(j+1)
   if tail:
    loss=(592-W)**2+(2250 if q and q<5 else 0)
    new=(tail[0]+1,loss+tail[1],[[b[:] for b in runs]]+tail[2])
    if not p or new[:2]<p[:2]:p=new
  return p
 plan=best(0)
 if not plan:return []
 return plan[2]
def moves(im,demand):
 opts=spare(im)
 if sum(m for a,b,m,n in opts)<demand:return None
 for _ in range(demand):
  o=min([s for s in opts if s[3]<s[2]],key=lambda a:((a[3]+1)/a[2],a[0]));o[3]+=1
 return [[(a+b-n)//2,(a+b-n)//2+n] for a,b,_,n in opts if n]
def paper_shift(im,cuts,t,b):
 ops=[]
 top=sum(h-l for l,h in cuts if l<t);bottom=sum(h-l for l,h in cuts if h>b)
 y=0;offset=0
 for start,end in [q for q in cuts if q[0]<t]+[[t,t]]:
  if offset:ops.append(crop([61,y,696,start],61,y+offset))
  offset-=end-start;y=end
 assert offset==-top
 offset=bottom;y=b
 for start,end in [q for q in cuts if q[0]>b]:
  ops.append(crop([61,y,696,start],61,y+offset))
  offset-=end-start;y=end
 assert not offset
 # Extend only the side rails vertically. Sample paper from the unlettered shoulder.
 T=t-top;B=b+bottom
 ops.extend([copy([61,t,83,b],61,T,22,B-T),copy([677,t,696,b],677,T,19,B-T)])
 for i in range(T,B,16):
  for l,r,u in [(83,280,102),(280,477,472),(477,677,97)]:
   ops.append(copy([u,452,u+r-l,466],l,i,r-l,min(16,B-i)))
 return ops,T,B
