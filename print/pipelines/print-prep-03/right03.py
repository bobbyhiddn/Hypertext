"""Integer line breaking on the unscaled source runs. Titles and citations always lead."""
from frame03 import *
def scale0(y):return round(y*1034/1536)
def between(a,b):
 return max(0,b-a),max(0,scale0(b)-scale0(a))
def advance(y,rule):
 n,t=rule;q=y+n
 while scale0(q)-scale0(y)<t:q+=1
 return q
def interp(k,j):
 z=v.labels(k)[j];gap=[4,2]
 if v.ht(z)>48:
  mid=z['b'][1]+v.ht(z)/2
  a,b=[v.getbb([t for t in z['components'] if ((t[1]+t[3])/2<mid)==f])for f in (True,False)]
  gap=[max(u,w)for u,w in zip(gap,between(a[3],b[1]))]
 return tuple(gap)
def passage(k,j):
 a,f=v.labels(k)[j-1:j+1]
 addr,parts,ns,lg=verse_parts(k,j)
 head=between(a['b'][3],f['b'][1])
 regular=interp(k,j)
 # End lines at real spaces. Keep the three marks of BROTHER's ellipsis together.
 def widths0(i,e,limit):
  z=parts[i:e];gaps=[]
  for p,q in pairwise(z):
   gaps.append(q['b'][0]-p['b'][2] if p['line']==q['line']else ns)
  keep=[t if max(v.ht(p),v.ht(q))<=6 else min(6,t) for t,p,q in zip(gaps,z,z[1:])]
  width=sum(v.width(t)for t in z)
  want=width+sum(gaps)
  if width+sum(keep)>limit:return
  while width+sum(gaps)>limit:
   ix=max(range(len(gaps)),key=lambda i:(gaps[i]-keep[i],gaps[i],-i))
   gaps[ix]-=1
  x=0;row=[]
  h=max((t['base']-t['b'][1]for t in z),default=0)
  d=max((t['b'][3]-t['base']for t in z),default=0)
  for t,delta in zip(z,gaps+[0]):
   row.append((t,x,h+t['b'][1]-t['base']));x+=v.width(t)+delta
  return row,x,h+d,max(0,want-x)
 @cache
 def line(i,e,limit):
  intro=i==-1
  left=v.width(a)+max(16,head[0]+2)+v.width(addr)if intro else 0
  if intro and e:left+=max(6,min(10,parts[0]['b'][0]-addr['b'][2]))
  q=widths0(max(i,0),e,limit-left)
  if q is None:return
  row,w,h,paid=q
  height=max(h,v.ht(a),v.ht(addr))if intro else h
  result=[(a,0,(height-v.ht(a))//2),(addr,v.width(a)+max(16,head[0]+2),(height-v.ht(addr))//2)]if intro else []
  result.extend((t,x+left,y+(height-h)//2)for t,x,y in row)
  return left+w,height,result,paid
 def run(start,small=False):
  # Keep a frontier of actual bottom rows at each valid word break.
  candidates={-1:{start:(0,[])}}
  for i in range(-1,len(parts)):
   prev=candidates.get(i,{})
   best=float('inf')
   for y,(total,lines)in sorted(prev.items()):
    if total>=best:continue
    best=total
    top=y if not lines else advance(y,head if len(lines)==1 else regular)
    for e in range(i+1,len(parts)+1):
     if e and e<len(parts)and v.ht(parts[e-1])<8 and v.ht(parts[e])<8:continue
     L=PANE;row=line(i,e,RIGHT-L)
     if not row:break
     if top+row[1]>QA:
      L=TURN;row=line(i,e,RIGHT-L)
      if not row:break
     width,ht,r,paid=row
     if top+ht>QB:continue
     cost=total+1750+paid*120+int(.012*(RIGHT-L-width)**2)+(5200 if i<0 and e else 0)
     if j==3 and e==len(parts) and width>RIGHT-TURN:cost+=11000
     if width<.38*(RIGHT-L):cost+=2500
     if e<len(parts) and e and v.width(parts[e-1])<14:cost+=1000
     v0=candidates.setdefault(e,{})
     if top+ht not in v0 or v0[top+ht][0]>cost:
      v0[top+ht]=(cost,lines+[(top,ht,width,r)])
  return candidates.get(len(parts),{})
 return run
def quotes(k):
 lab=v.labels(k);a,b=[passage(k,j) for j in (1,3)]
 vg=between(lab[1]['b'][3],lab[2]['b'][1])
 nt_end=lab[3]['b'][3]
 A,B,H=language(k,v.master(k));src_y=min(H['b'][1],B[0]['b'][1]);ng=between(nt_end,src_y)
 choices=[]
 for ot,(s,otrows)in a(TOP).items():
  for nt,(t,ntrows)in b(advance(ot,vg)).items():
   if advance(nt,ng)>NOTES:continue
   choices.append((s+t,nt,otrows,ntrows))
 ok(choices,k,'verse overflow',vg,ng)
 score,last,ot,nt=min(choices,key=lambda q:(q[0],q[1]))
 # Distribute excess across all lines. Re-check every integer rounding at trim.
 rows=ot+nt
 room=QB-last
 for delta in range(room,-1,-1):
  at=[u+round(delta*i/(len(rows)-1))for i,(u,*_)in enumerate(rows)]
  valid=True
  for i,(y,(u,ht,w,r))in enumerate(zip(at,rows)):
   if y+ht>QA and w>RIGHT-TURN:valid=False;break
   if i:
    block=i>=len(ot);j=3 if block else 1
    floor=vg if i==len(ot)else between(lab[j-1]['b'][3],lab[j]['b'][1]) if i in (1,len(ot)+1) else interp(k,j)
    if advance(at[i-1]+rows[i-1][1],floor)>y:valid=False;break
  if valid and advance(at[-1]+rows[-1][1],ng)<=NOTES:break
 ok(valid,k,'registration')
 result=[];meta=[]
 for j,tt,loc in [(1,ot,at[:len(ot)]),(3,nt,at[len(ot):])]:
  boxes=[];seen=[]
  for m,((_,h,w,pieces),y)in enumerate(zip(tt,loc)):
   left=TURN if y+h>QA else PANE
   x=left+(RIGHT-left-w)//2
   for i,(f,dx,dy)in enumerate(pieces):
    group=j-1 if not i and not m else j
    result.append((f,x+dx,y+dy,f'v{j}.{m}.{i}',group))
    seen.extend(f.get('ids',[]))
   boxes.append([x,y,x+w,y+h])
  if k=='w008' and j==1:seen+=stone_excess()
  ok(sorted(seen)==list(range(len(lab[j]['cores'])+int((k,j)in pairs))),k,'coverage',j)
  meta.append(dict(verse=j,intro=1,rows=boxes))
 return result,meta
def check(k):
 try:
  f,m=quotes(k);return k,True,m
 except Exception as e:return k,False,str(e)[:200]
if __name__=='__main__':
 with ProcessPoolExecutor(max_workers=4)as pool:report=list(pool.map(check,W))
 write(D/'verse-test.json',report)
 print('held',[(k,t)for k,s,t in report if not s][:20])
 for k,s,t in report:
  if s and k in ['w006','w014','w025','w057','w003','w090']:print(k,t)
