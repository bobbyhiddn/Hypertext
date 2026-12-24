from base import *
from statistics import mean
def trimbox(box):
 l,t,r,b=box
 return [31+round(l*689/1024),8+round(t*1034/1536),31+round(r*689/1024),8+round(b*1034/1536)]
def strength(c):
 # Luminance span between solid strokes and adjacent paper. Ignore an
 # isolated outlier at either end when sampling antialiased letter runs.
 h=c.convert('L').histogram();n=sum(h)
 def q(p):
  count=0
  for i,z in enumerate(h):
   count+=z
   if count>=p*n:return i
 return q(.9)-q(.05)
def measure(im,old,out,trim,f):
 rec={'role':f['role']}
 for name,x,y,fn in [('native',im,out,list),('print',old,trim,trimbox)]:
  a=fn(f['src']);b=fn(f['dst'])
  src=x.crop(a);dst=y.crop(b)
  rec[name]=[strength(src),strength(dst)]
  if name=='native':require(src.size==dst.size)
  else:require(abs(src.width-dst.width)<=1 and abs(src.height-dst.height)<=1)
  # Confirm each original dark stroke still has a dark neighbour at trim scale.
  # Check at the edge of every accent, reference and punctuation mark.
  if name=='print':
   dark=src.getchannel('R').point(lambda z:255 if z<102 else 0)
   ref=y.getchannel('R').crop((b[0]-2,b[1]-2,b[0]+src.width+2,b[1]+src.height+2))
   cover=ref.filter(ImageFilter.MinFilter(5)).crop((2,2,2+src.width,2+src.height)).point(lambda z:255 if z<142 else 0)
   lost=ImageChops.subtract(dark,cover).histogram()[255]
   rec['missed']=lost
 return rec
def audit(k,g,v,out,trim,z):
 im,old,ref,c=load(k)
 if k=='l002':
  require(pixels(trim.crop((0,384,750,558)))==pixels(old.crop((0,384,750,558))))
  require(pixels(trim.crop((0,599,750,1050)))==pixels(old.crop((0,599,750,1050))))
  return [measure(im,old,out,trim,f) for f in z['fields'][-8:]]
 checkroles(im,out,z['fields']);fit_roles(z['fields'])
 require(out.crop((0,1028,1024,1429)).tobytes()==im.crop((0,1028,1024,1429)).tobytes())
 require(trim.crop((0,705,750,942)).tobytes()==old.crop((0,705,750,942)).tobytes())
 return [measure(im,old,out,trim,f) for f in z['fields']]
def issues(rows):
 return [(q['role'],q['native'],q['print'],q['missed']) for q in rows if q['missed'] or any(q[key][1]<q[key][0] for key in ('native','print'))]
