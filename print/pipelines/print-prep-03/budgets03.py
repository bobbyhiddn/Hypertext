"""Optimistic and exact estimates for the unscaled lines, separated by measured gaps."""
import json
from functools import cache
S=json.load(open('survey.json'))
def verse(r,j,w,minimum=6,pad=1):
 dots,lg=r['D'][j];gap=r['gaps'][j*2]+pad;g=max(4,lg)
 def row(i,b):
  tot=0;up=dn=0
  for p in range(i,b):
   width,h,base,sp=dots[p]
   if i!=p:tot+=max(gap,15) if p==1 else min(sp,minimum)
   tot+=width
   if p<2:base=h
   up=max(up,base);dn=max(dn,h-base)
  return tot,up+dn
 @cache
 def dp(i):
  if i==len(dots):return 0,0,[]
  opts=[]
  for end in range(i+1,len(dots)+1):
   width,h=row(i,end)
   if width>w:break
   if end==1:continue
   tail=dp(end)
   if tail:
    opts.append((h+tail[0]+((gap if i==0 else g) if end<len(dots) else 0),(w-width)**2+tail[1],[(end,width,h)]+tail[2]))
  return min(opts)if opts else None
 return dp(0)
def notes(r,sp=1):
 a,b=r['lang']
 hh=lambda a:a[3]-a[1]
 # Compact entire original references where they fit, in their own rows.
 top=max(hh(a[0]),hh(b[0]))
 first=max(hh(q[0])+q[1][1]-q[0][3]+sp for q in [a,b])
 both=max(q[2][3]-q[1][1]+first+sp for q in [a,b])
 ref=max(both+q[3][1]-q[2][3]+sp for q in [a,b])
 return ref+sum(max(z[3]for z in q[3:])-min(z[1] for z in q[3:])for q in [a,b])+11
def survey(r,w,space=6):
 a,b=[verse(r,j,w,space) for j in (0,1)]
 if not a or not b:return [1000,0,0,r['name']]
 z=r['gaps'][1]+1+a[0]+b[0]
 n=notes(r)
 return [650+z+max(14,(r['sep']+2)//2),1222-n-max(14,(r['sep']+2)//2),z,r['name']]
if __name__=='__main__':
 for width in (421,430,440,460,480,510,520,540):
  data=[survey(r,width) for r in S]
  print(width,'hard',sorted(data,reverse=True)[:6],'best',max((sum(a<=y<=b for a,b,*_ in data),y) for y in range(920,1021)))
 print('tall notes',sorted(data,key=lambda q:q[1])[:8])
 for r in S:
  a,b,z,name=survey(r,430)
  if a>980 or b<965 or name in ('FLOOD','METHUSELAH'):
   print(r['k'],name,a,b,r['sep'],[p[2] if p else [] for p in [verse(r,j,430)for j in(0,1)]])
