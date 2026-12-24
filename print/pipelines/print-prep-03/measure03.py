"""Fit unbroken counts and shaped lines in a single registered panel."""
from contacts03 import *
def stone_words():
 _,hd,phrases,rep,cc,hc=play.tokens('w008','F')
 result=[];used=[]
 for f in phrases:
  l,t,r,d=f['b'];ids=[i for i,(b,p,c) in enumerate(cc) if l<=b[0]and b[2]<=r and t<=b[1]and b[3]<=d]
  ok(play.phrase(cc,[(i,0,0)for i in ids])['digest']==f['digest'])
  gaps=[(a,b) for a,b in v.intervals0({x for i in ids for x,y in cc[i][1]}) if b-a>=5]
  words=f['token'].split()
  for s,(lo,hi)in zip(words,pairwise([l]+[b for a,b in gaps]+[r]),strict=True):
   part=[i for i in ids if lo<=cc[i][0][0]and cc[i][0][2]<=hi]
   tile=play.phrase(cc,[(i,0,0)for i in part])
   tile.update(token=s,id=len(result),base=f['base'],parent=f['digest'])
   result.append(tile);used.extend(part)
 ok(sorted(used)==list(range(len(cc))))
 ok(' '.join(q['token']for q in result)==rows['w008']['ability'])
 return dict(hd,base=hd['b'][3]),result,rep
def atoms(k):
 if k=='w008':playing(k);return stone_words()
 return playing(k)
def allowed(ts,j):
 if j>=len(ts):return True
 w=ts[j-1]['token']
 if ts[j]['token']=='or' or w in ('COMPLEXITY','LORE','CONTEXT','or','up') or (j>=2 and ts[j-2]['token']=='up'and w=='to'):return False
 return True
def tabular(k):
 hd,ts,_=atoms(k)
 out={}
 for i in range(len(ts)):
  if i and not allowed(ts,i):continue
  for j in range(i+1,len(ts)+1):
   if not allowed(ts,j):continue
   rr=ts[i:j]
   if c.stretch(rr,1.2,5)>467:break
   wt=5
   row=c.line(rr,81,0,wt,1.2);profile=deck5.profile5(row,20)
   up=min(a for a,b in profile.values());dn=max(b for a,b in profile.values())
   out[i,j]=[c.stretch(rr,1.2,0),dn-up]
 return [k,[q['token']for q in ts],[(i,j,x,y)for (i,j),(x,y)in out.items()]]
def earliest(r,small,wide,start,finish,sp=7,air=6):
 k,words,opts=r
 q={0:(707,[])}
 for i,j,x,ht in opts:
  if i not in q:continue
  w=x+sp*(j-i-1)+2
  if w>wide:continue
  y=max(q[i][0],start if w>small else 0)
  if w>small and y+ht>finish:continue
  top=y+ht+air+int(words[j-1].endswith('.'))*6
  if j not in q or q[j][0]>top:q[j]=top,q[i][1]+[(i,j,round(w),y,y+ht)]
 return q.get(len(words),(9999,[]))
if __name__=='__main__':
 with ProcessPoolExecutor(max_workers=4)as pool:out=list(pool.map(tabular,W))
 write(D/'play-widths.json',out)
 for small in (318,330,340,350,360,370):
  for sp in (6,8):
   counts=[(earliest(q,small,427,915,1014,sp)[0],q[0])for q in out]
   print(small,sp,sorted(counts,reverse=True)[:7])
 for q in out:
  if q[0] in ('w004','w006','w008','w010','w014','w017','w020','w028','w088'):
   print(q[0],earliest(q,340,427,915,1014,7))
