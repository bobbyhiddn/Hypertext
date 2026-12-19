from air import *
from collections import Counter
def edges(n):
 im=Image.open(Path('build01')/('w%03d.png'%n))
 # Detect the first bright row in the rarity badge and final bright row in the series lettering.
 def extent(x,r,lo,hi,th=98):
  d=im.getchannel('R').crop((x,lo,r,hi)).point(lambda v:255 if v>th else 0)
  g=d.getbbox()
  return (g[1]+lo,g[3]+lo) if g else None
 def low(x,r,lo,hi):
  a=im.getchannel('R').crop((x,lo,r,hi))
  return [(i+lo,x[0],x[1]) for i in range(hi-lo) if (x:=a.crop((0,i,a.width,i+1)).getextrema())]
 foot=next(i for i,m,M in low(120,425,1017,1048) if M<93)
 f=extent(109,355,foot,1070,78)
 gold=next((i for i,m,M in low(111,726,189,216) if m<125),None)
 start,end=next((a,b) for a,b in bands(im,115,726,378,432) if b-a>=9)
 return foot,f,gold,start,end,bands(im,97,740,72,211,132),bands(im,198,590,100,170,135),bands(im,107,722,377,475,125),bands(im,122,689,984,1046,132)
if __name__=='__main__':
 d=[edges(n) for n in range(1,91)]
 for j in range(5): print(Counter(q[j]for q in d).most_common(24))
 for i,q in enumerate(d):
  if i+1 in [1,2,3,25,33,36,38,39,42,47,51,76,82,86,89,90] or q[0]not in [1031,1032,1033,1034,1035,1036]:print(i+1,q)
 S=Path('../print-prep-03/run01/frame')
 for i in range(1,31):
  f=Image.open(S/f'l{i:03}.png');print(i,[q for q in bands(f,97,734,679,814,113)if q[1]-q[0]>=18],end='; ')
 print()
