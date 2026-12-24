from base import *
from itertools import combinations
def gaps(k,rect,n):
 im=load(k)[0];l,t,r,b=rect
 ch=im.getchannel('R')
 def edge(x):return ch.crop((x,t,x+1,b)).getextrema()[0]
 raw=[x for x in range(l,r) if edge(x)<146]
 best=sorted([(y-x-1,x+1,y) for x,y in pairwise(raw) if y-x>1],reverse=True)
 if n:
  print('low',n,len(best),best[n-2:n+1])
 return sorted((a+b)//2 for _,a,b in best[:n-1])
for k in ('w003','w004','w008'):
 im,pr,z,c=load(k);print(k,c['OT_VERSE_LINE'],c['NT_VERSE_LINE'])
 for rect in ((82,827,952,862),(84,863,949,897),(77,962,962,1004)):
  print(rect,gaps(k,rect,0))
 for field in z['fields'][:5]:
  print(field['role'],field['src'],field['text'])
 print('text lines',[(i,im.crop((86,i,949,i+1)).getchannel('R').getextrema()[0]) for i in range(852,876)])
