from pilot import *
def components(img,t):
 m=img.point(lambda v:255 if v<t else 0)
 mask=bytearray(m.tobytes());w,h=m.size
 for i in range(w*h):
  if not mask[i]:continue
  stack=[i];mask[i]=0;p=[]
  while stack:
   n=stack.pop();y,x=divmod(n,w);p.append((x,y))
   for z in (n-w,n-1,n+1,n+w,n-w-1,n-w+1,n+w-1,n+w+1):
    if 0<=z<w*h and mask[z] and abs(z%w-x)<=1:
     mask[z]=0;stack.append(z)
  yield p
def bb(p):
 x,y=zip(*p);return min(x),min(y),max(x)+1,max(y)+1
def comb(k,hi=False):
 x,y,u,v=bounds(k,hi)
 im=get(k,hi).crop((x,y,u,v)).convert('L')
 for t in [75,100,125,153]:
  a=[bb(p) for p in components(im,t)];h=35 if hi else 23
  print(k,hi,t,[(i+x,j+y,r-i,b-j) for i,j,r,b in a if b-j>h])
if __name__=='__main__':
 sheet=Image.new('RGB',(1186,840),'#777777')
 for j,k in enumerate(('w003','w004','w076')):
  comb(k);comb(k,True)
  im=get(k)
  sheet.paste(im.crop((83,448,676,534)).resize((1186,172),Image.Resampling.NEAREST),(0,280*j))
  for n,c in enumerate([218,240,611,642,313]):
   sheet.paste(im.crop((c-18,480,c+19,496)).resize((222,96),Image.Resampling.NEAREST),(n*235,280*j+176))
 sheet.save(out/'detail.png')
