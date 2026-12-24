"""Keep each actual citation with the heading. Transfer all verse words in strict ink order."""
from lesson4 import *
from statistics import median
def asset(im,parent,ids):
 q=[p for i in ids for p in parent['cores'][i]]
 x,y,r,d=bb=box(q);u,v,a,b=parent['bb']
 core=Image.new('L',(r-x,d-y))
 for i,j in q:core.putpixel((i-x,j-y),255)
 raw=im.crop((x-1,y-1,r+1,d+1))
 m=Image.new('L',raw.size);m.paste(core,(1,1))
 fringe=ImageChops.multiply(mask(raw,205),m.filter(ImageFilter.MaxFilter(3)))
 raw.putalpha(fringe)
 return dict(b=list(bb),bb=[x-1,y-1,r+1,d+1],role=parent['role'],text=parent['text'],ids=ids,
   reg=parent['reg'],mask=core,raw=raw)
def pieces(k,j):
 im=original(k)[0];f=labels(k)[j];g=f['components'];top=f['b'][1]
 lines=[list(range(len(g)))]
 if ht(f)>48:
  mid=top+ht(f)/2
  lines=[[n for n,a in enumerate(g) if ((a[1]+a[3])/2<mid)==first] for first in [True,False]]
 bounds=[getbb([g[i] for i in row]) for row in lines]
 require(all(b-t<=42 for l,t,r,b in bounds),k,j,'interlocked',bounds)
 dash,=[q for q in g if q[2]-q[0]>=18 and q[3]-q[1]<=9 and q[1]<top+29]
 ref=[i for i in lines[0] if g[i][2]<dash[0]]
 lines[0]=[i for i in lines[0] if i not in ref]
 addr=asset(im,f,ref);addr['role']+='-ref'
 addr['text']=wordcopy(k)[f['role'].upper()+'_VERSE_REF']
 require(80<=width(addr)<=370 and dash[0]-addr['b'][2]>=4 and all(g[i][0]>=dash[0] for i in lines[0]),k,j,'reference',dash,addr['b'])
 bands=[];sizes=[];covered=list(ref)
 for n,row in enumerate(lines):
  baseline=round(median(g[i][3] for i in row if g[i][3]-g[i][1]>=16))
  ps=[p for i in row for p in f['cores'][i]]
  gaps=intervals0({x for x,y in ps})
  gaps=[(a,b) for a,b in gaps if b-a>=6 and a>dash[2]+20 or b-a>=6 and n]
  # No break after the em dash. Preserve all spaces inside a continuous line.
  left=min(x for x,y in ps)
  for a,b in gaps+[(max(x for x,y in ps)+1,None)]:
   ix=[i for i in row if left<=g[i][0]<g[i][2]<=a]
   require(ix,k,j,'empty')
   tile=asset(im,f,ix);tile.update(line=n,base=baseline)
   require(tile['b'][0]==left and tile['b'][2]==a)
   covered.extend(ix);bands.append(tile)
   if b is not None:sizes.append(b-a)
   left=b
 require(sorted(covered)==list(range(len(g))) and len(bands)>0,'cover')
 require(sum(t['mask'].histogram()[255] for t in bands+[addr])==f['mask'].histogram()[255])
 lspace=max([4]+[q[1]-p[3]+1 for p,q in pairwise(bounds)])
 return addr,bands,round(median(sizes)) if sizes else 10,lspace
def pack(k,j):
 label,full=labels(k)[j-1:j+1];addr,parts,newspace,linegap=pieces(k,j)
 floor0=full['b'][1]-label['b'][3];N=len(parts)
 @cache
 def row(i,u):
  dx=[0]
  for a,b in pairwise(parts[i:u]):
   sep=b['b'][0]-a['b'][2] if a['line']==b['line'] else newspace
   dx.append(dx[-1]+width(a)+sep)
  high=max(z['base']-z['b'][1] for z in parts[i:u])
  low=max(z['b'][3]-z['base'] for z in parts[i:u])
  placed=[(z,x,high+z['b'][1]-z['base']) for x,z in zip(dx,parts[i:u])]
  return dx[-1]+width(parts[u-1]),high+low,placed
 def column(w):
  headgap=max(floor0+3,21)
  if max(width(label),width(addr))>w:return
  headwidth=width(label)+headgap+width(addr)
  if headwidth<=w:
   h=max(ht(label),ht(addr))
   title=[(label,0,(h-ht(label))//2),(addr,width(label)+headgap,(h-ht(addr))//2)]
   wrapped=[(headwidth,h,title)]
  else:
   wrapped=[(width(label),ht(label),[(label,0,0)]),(width(addr),ht(addr),[(addr,0,0)])]
  @cache
  def find(i):
   if i>=N:return 0,0,[]
   best=None
   for stop in range(i+1,N+1):
    r,h,z=row(i,stop)
    if r>w:break
    rest=find(stop)
    if rest is None:continue
    score=rest[1]+(w-r)**2
    if r<.38*w:score+=50000
    val=h+(linegap if stop<N else 0)+rest[0],score,[(r,h,z)]+rest[2]
    if best is None or (val[0]+score/8000,score)<(best[0]+best[1]/8000,best[1]):best=val
   return best
  ready=find(0)
  if ready is None:return
  outlines=wrapped+ready[2]
  air=[floor0+2]*len(wrapped)+[linegap]*(len(ready[2])-1)
  height=sum(z[1] for z in outlines)+sum(air)
  return dict(height=height,lines=outlines,air=air,intro=len(wrapped),score=ready[1],width=w)
 return column
@lru_cache(2)
def columns(k):
 left,right=pack(k,1),pack(k,3)
 gap=max(32,ledger(k)[1]+3)
 opts=[]
 for w in range(320,581,2):
  a,b=left(w),right(890-gap-w)
  if not a or not b:continue
  h=max(a['height'],b['height'])
  score=h+.15*abs(a['height']-b['height'])+.05*abs(w-b['width'])+(a['score']+b['score'])/15000
  opts.append((score,h,w,gap,a,b))
 require(opts,k,'column width')
 return min(opts,key=lambda x:x[:3])
def space(k):
 return labels(k)[0]['b'][1]-data['entries'][k]['observation']['body']['box'][3]
def maximum(k):
 return labels(k)[3]['b'][3]-columns(k)[1]-space(k)-2
if __name__=='__main__':
 ct=Counter()
 for k in simple+more+joins:
  try:
   _,h,w,gap,a,b=columns(k);allow=maximum(k)
   if k in simple or allow<790:print(k,'h',h,'w',w,b['width'],'air',space(k),'end',allow)
   ct[allow//10]+=1
  except Exception as e:print('held',k,e)
 print(ct)
