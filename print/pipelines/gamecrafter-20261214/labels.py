from placement import *
def detect(f):
 im=Image.open(f);T=im.crop((0,58,825,118))
 def profile(l,r,fn):
  count=[sum(fn(T.getpixel((x,y)))for x in range(l,r)) for y in range(60)]
  spans=[(i+58,j+58) for i,j in runs([n>0 for n in count])if j-i>=5]
  return spans
 num=profile(117,151,lambda p:p[0]<119)
 pill=profile(195,226,lambda p:min(p)>148)
 gem=profile(717,732,lambda p:max(p)>110)
 title=profile(612,693,lambda p:max(p)>100)
 return (num,pill,gem,title)
if __name__=='__main__':
 z={f.stem:detect(f) for f in sorted((D/'margin02').glob('w*.png'))if f.stem!='w000'}
 for j in range(4):
  print(Counter(tuple(r[j]) for r in z.values()).most_common(10))
 for k in ['w001','w002','w003','w032','w034','w036','w076','w090']:print(k,z[k])
