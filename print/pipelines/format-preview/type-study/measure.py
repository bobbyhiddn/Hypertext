from assets import *
import itertools,statistics,collections
def components(img,x0,y0,x1,y1,t=115):
 a=img.crop((x0,y0,x1,y1)).convert('L').point(lambda v:255 if v<t else 0)
 w,h=a.size
 mask=bytearray(a.tobytes())
 for i in range(w*h):
  if not mask[i]:continue
  left=right=i%w;top=bottom=i//w;mask[i]=0;stack=[i];count=0
  while stack:
   n=stack.pop(); y,x=divmod(n,w);count+=1
   left=min(left,x);right=max(right,x);bottom=max(bottom,y)
   for s in (n-w,n-1,n+1,n+w,n-w-1,n-w+1,n+w-1,n+w+1):
    if 0<=s<w*h and mask[s]:
     mask[s]=0;stack.append(s)
  yield left+x0,top+y0,right+1+x0,bottom+1+y0,count
def runs(b):
 return [(s[0][0],s[-1][0]+1) for k,g in itertools.groupby(enumerate(b),lambda v:v[1]) if k for s in [list(g)]]
def rows(im,x0,x1,limit=96,n=2):
 mask=im.crop((x0,0,x1,1050)).convert('L').point(lambda v:255 if v<limit else 0)
 vals=mask.resize((1,1050),Image.Resampling.BOX)
 return [v>=(n*255/(x1-x0)) for v in vals.getdata()]
def analyse(im):
 cc=list(components(im,86,469,671,527,112))
 chars=[(x,y,u,v,n) for x,y,u,v,n in cc if 4<=u-x<=16 and 7<=v-y<=21 and n>=11]
 freq=collections.Counter(b-y for x,y,r,b,n in chars)
 return chars,freq
def lot_grid():
 grid=Image.new('RGB',(3*560,10*272),'#eae5d9')
 for i in range(30):
  k=f'l{i+1:03}';im=trim(k);x=(i%3)*560;y=i//3*272
  grid.paste(im.crop((56,450,696,765)).resize((538,265)),(x+20,y))
  ImageDraw.Draw(grid).text((x,y+90),str(i+1),fill='black')
 grid.save('checks/lots.jpg',quality=90)
if __name__=='__main__':
 lot_grid()
 lots=json.loads((series/'lots/manifest.json').read_text())['lots']
 for l in lots:
  print(l['id'],str(l['recipe'])[:190])
 for k in cards:
  if not k.startswith('w'):continue
  im=trim(k)
  chars,freq=analyse(im)
  r=runs(rows(im,84,672,101,6))
  print(k,len(ref[k]['body']),freq.most_common(4),[(x,y) for x,y in r if 420<x<540])
  if k in ('w003','w004','w065','w001','w085'):
   print('body',collections.Counter((y,v) for x,y,u,v,n in chars).most_common(9))
   print('lower',[(x,y) for x,y in r if 534<x<1000])
