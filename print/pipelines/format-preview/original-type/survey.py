from probe import *
def dark(c,t=118):return c.convert('L').point(lambda v:255*(v<t))
def groups(im,rect,t):
 m=dark(im.crop(rect),t)
 return [(u+rect[1],v+rect[1]) for u,v in spans(m.getprojection()[1])]
def paper(im):
 ds=[]
 for x,X,a,b,p in [(61,695,59,68,4),(61,695,137,165,6),(61,695,358,374,5),(78,678,390,397,5),(78,678,429,440,6),(83,676,558,614,5),(83,676,646,702,5),(82,676,979,991,6)]:
  blank=[not x for x in dark(im.crop((x,a,X,b)),134).getprojection()[1]]
  ds.extend((u+a,v+a,v-u-p) for u,v in spans(blank) if v-u>p)
 return ds
def distribution():
 g=Counter();d=Counter();f=Counter();a=Counter()
 for k in cards:
  if k[0]=='l':continue
  im=get(k); r=groups(im,(84,448,675,528),98)
  g[tuple(r[:2])]+=1
  ds=paper(im);tot=sum(o[2] for o in ds);d[tot]+=1
  y=get(k,True)
  z=groups(y,(80,653,954,772),118)
  f[tuple(z[:2])]+=1
  if k in ('w003','w004','w001','w002','w005','w006','w076','w038') or tot<18:
   print(k,'print',r,'blank',tot,ds,'native',z)
  a[tuple(groups(im,(80,440,679,540),80))]+=1
 print('print',g.most_common(12));print('spacing',sorted(d.items()));print('source',f.most_common(8));print('all',a.most_common(12))
if __name__=='__main__': distribution()
