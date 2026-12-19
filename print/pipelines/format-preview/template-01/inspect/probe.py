from pathlib import Path
from PIL import Image
from collections import defaultdict
f=Path(__file__).resolve().parents[2]
im=Image.open(f/'whole-face-01/review/series/2026-Q1/cards/003-mighty/outputs/card_1024x1536.png')
p=im.load()
def components(c):
 while c:
  q=[c.pop()]
  for x,y in q:
   for a in (-1,0,1):
    for b in (-1,0,1):
     t=x+a,y+b
     if t in c:c.remove(t);q.append(t)
  yield q
for level in [155,184]:
 by=defaultdict(list)
 for pts in components({(x,y) for y in range(685,770) for x in range(82,954) if p[x,y][0]<level}):
  X,Y=zip(*pts)
  a,b,r,d=min(X),min(Y),max(X)+1,max(Y)+1
  if len(pts)>2:by[0 if d<=719 else 1 if d<=745 and b>=714 else 2 if b>=740 else 3].append((a,b,r,d,len(pts)))
 for line,u in sorted(by.items()):
  print('level',level,line,len(u))
  print(' '.join('%d-%d:%d-%d/%d'%(a,r,b,d,n) for a,b,r,d,n in sorted(u) if line==3 or (line==0 and (175<a<354 or 494<a<594 or 736<a<947)) or (line==1 and (a<367 or a>650)) or (line==2 and a>710)))
im.crop((28,617,996,850)).save(f/'template-01/inspect/panel.png')
