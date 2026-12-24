import ink04 as b,source
from collections import defaultdict
tot=defaultdict(list);need=[]
for i in range(1,91):
 k='w%03d'%i;z,g,p,w=b.DATA[k]=source.load(k)
 a=b.layout(1,k)[0]
 def ht(j,W=None,m=None):
  x,y,r,bottom,style=a[j]
  ops=b.options(k,j,(x,y,x+W if W else r,bottom,m or style))
  return ops[0][0] if ops else 999
 H=[ht(j)for j in range(5)]
 air=b.floor(k,'NT and notes');v=b.floor(k,'verses');ab=b.floor(k,'ability')
 for j,t in enumerate(H):tot[j].append((t,k))
 tot['air'].append((air,k));tot['v'].append((v,k));tot['ab'].append((ab,k))
 if i in [6,25,29,40,57,61,90] or H[0]>=165:
  print(k,H,'av',air,v,ab)
  for j in [1,2]:
   print('  verse',j,[(W,ht(j,W))for W in [421,430,441,444,445,446,449,454]], 'gaps',b.floor(k,['','OT title','NT title'][j]),b.floor(k,'verse lines '+str(2*j-1)))
 if i==90:print('note',g[3],b.options(k,3,a[3]),[t for t in z['spacing'] if 'note4' in t[1]])
for key,h in tot.items():print(key,sorted(h,reverse=True)[:6])
