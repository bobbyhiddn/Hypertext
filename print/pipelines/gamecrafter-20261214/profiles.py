from air import *
from collections import Counter
def areas(im,th=130):
 b=lambda x,r,y,t,lim=th:bands(im,x,r,y,t,lim)
 G=[b(100,735,78,110),b(107,725,161,212),b(107,722,377,416),b(105,727,418,441),b(105,727,453,473),b(120,700,1007,1047)]
 return G
def dark(im,x,r,y,t,th):
 a=im.getchannel('R').crop((x,y,r,t))
 return [(i+y,j+y) for i,j in runs([a.crop((0,k,r-x,k+1)).getextrema()[1]<th for k in range(t-y)]) if j-i>=4]
def info(im):
 f=dark(im,109,357,1020,1079,90)
 q=next((s for s in f if s[1]-s[0]>=8),None)
 return q,f,areas(im)
if __name__=='__main__':
 d=[info(Image.open(Path('build01')/f'w{i:03}.png')) for i in range(1,91)]
 for key in sorted(set(a for a,b,c in d)):
  sub=[(i+1,v)for i,v in enumerate(d)if v[0]==key]
  print(key,len(sub),sub[0],min((sum(max([t-l for l,t in col]+[0])for col in v[2][:5]),i)for i,v in sub))
 print('minb',[(i+1,v[2][5])for i,v in enumerate(d) if max([t-l for l,t in v[2][5]]+[0])<5])
 S=Path('../print-prep-03/run01/frame')
 for i in [1,15,16,2,27,28]:
  im=Image.open(S/f'l{i:03}.png')
  print(i,[g for g in bands(im,98,735,45,1078,111) if g[1]-g[0]>7],dark(im,109,357,1020,1080,90))
