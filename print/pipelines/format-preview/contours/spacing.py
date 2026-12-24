"""Spacing trials for intact lettering. All calculations in source pixels."""
from originals import *
nums=['w005','w013','w015','w021','w035','w054','w056','w057','w084','w085']
def regions(k):
 im=get(k,True);d,pts,units=read_lines(k,im)
 assert not d['cross'] and (not d['edge'] or k=='w054')
 return im,d,pts
def spans_of_ink(k):
 im,d,pts=regions(k)
 for row,q in zip(d['rows'],pts):
  a,t,b,h=row['box'];pix={x for x,y in q}
  gaps=[(u+a,v+a) for u,v in spans([x not in pix for x in range(a,b)]) if v-u>=3]
  print('pitch',row['base'],str(a),','.join(f'{l}/{r-l}' for l,r in gaps),str(b))
def budget(k,im):
 base=[c for c in slack(k,im) if c[0]!='languages']
 for c in base:
  if c[0] in ('OT','NT') and c[1]<960:c[3]+=1
 pairs=[]
 for x,X in [(92,492),(545,942)]:
  gaps=[['languages',1078+a,1078+b,b-a-6,[(x,X)]] for a,b in spans([not g for g in dark(im.crop((x,1078,X,1236)),141).getprojection()[1]]) if b-a>6]
  pairs.append(gaps)
 extra=min(sum(c[3] for c in g) for g in pairs)
 return base,pairs,extra
def cuts_for(k,im,count=None):
 base,pairs,extra=budget(k,im)
 total=extra+sum(c[3] for c in base)
 if count is None:return total
 assert count<=total
 use=reclaim(base+([['pair',1090,1090+extra,extra,[]]] if extra else []),count)
 amount=sum(b-a for tag,a,b,col in use if tag=='pair')
 cuts=[c for c in use if c[0]!='pair']
 for col in pairs:cuts+=reclaim(col,amount)
 return cuts,amount
def pieces_for(data,pts,min_gutter):
 tokens=[]
 for j,(line,q) in enumerate(zip(data['rows'],pts)):
  pix={x for x,y in q};a,t,b,h=line['box']
  gaps=[(u+a,v+a) for u,v in spans([x not in pix for x in range(a,b)]) if v-u>=min_gutter]
  for l,r in zip([a]+[v for u,v in gaps],[u for u,v in gaps]+[b]):
   ins=[(x,y) for x,y in q if l<=x<r]
   x,t,R,B=boxof(ins);assert x==l and R==r
   tokens.append((j,l,t,r,B,line['base'],ins))
 return tokens
def lengths(p):
 @lru_cache(None)
 def info(i,j):
  sel=p[i:j];heights=[(b-t,d-b) for _,l,t,r,d,b,pts in sel]
  width=sum(r-l for _,l,t,r,d,b,pts in sel)
  up,dn=map(max,zip(*heights))
  return width,j-i-1,up+dn
 return info
def choices(p,maximum,N,m=5):
 inf=lengths(p)
 @lru_cache(None)
 def recurse(i,n):
  if n==0:return [()] if i==len(p) else []
  if inf(i,len(p))[0]+(len(p)-i-n)*m>n*maximum:return []
  options=[]
  for j in range(i+1,len(p)-n+2):
   w,g,h=inf(i,j)
   if w+g*m>maximum:break
   if w+g*8<220:continue
   for end in recurse(j,n-1):options.append(((i,j),)+end)
  return options
 return recurse(0,N)
if __name__=='__main__':
 for k in nums:
  im,d,pts=regions(k)
  print(k,content(k));spans_of_ink(k)
  for lo in (6,5):
   p=pieces_for(d,pts,lo);cnt=len(p)
   inf=lengths(p)
   assert cnt<=len(content(k).split())+1
   head=ink(im,[415,654,610,685],145)
   output=[]
   for f in (1.15,1.2):
    for N in range(2,5):
     candidates=choices(p,878/f,N,5)
     if not candidates:continue
     l=len(candidates);best=min(candidates,key=lambda z:(sum(inf(*v)[2] for v in z),sum((inf(*v)[0]+7*inf(*v)[1])**2 for v in z)))
     h=sum(inf(*v)[2] for v in best)+height(head)
     output.append((f,N,l,math.ceil(h*f+4*(N-1)+11-115)-cuts_for(k,im),[(v[1],inf(*v)[:2]) for v in best]))
     break
   print('gaps',lo,'n',cnt,'of',len(content(k).split()),'space',cuts_for(k,im),'best',output)
