"""Full source verse masks. Detect geometry from dark text rather than a fixed y cut."""
from units import *
from layout4 import width
from export import bullets
from verses import take
from dataclasses import dataclass
def getbb(b):return [min(q[0] for q in b),min(q[1] for q in b),max(q[2] for q in b),max(q[3] for q in b)]
def srcfield(im,reg,k,name,text):
 x,y,r,d=reg
 # Sternly exclude bronze frame rails. Include punctuation, marks and any
 # dark extension under the original plate. Never bisect an ink component.
 core=take(im,reg,145)
 cc=list(components(Image.merge('RGB',[ImageOps.invert(core)]*3),(0,0,r-x,d-y),145))
 keep=[];amber=[]
 for bb,ps in cc:
  dark=min(im.getpixel((a+x,b+y))[0] for a,b in ps)
  if dark<102:keep.append((translate(bb,x,y),ps))
  elif len(ps)>2:amber.append((translate(bb,x,y),len(ps),dark))
 require(keep,k,name)
 bounds=getbb([b for b,_ in keep])
 layer=Image.new('L',core.size)
 for _,pts in keep:
  for p in pts:layer.putpixel(p,255)
 # Track the one-pixel soft fringe separately. The actual core is carried whole.
 expanded=layer.filter(ImageFilter.MaxFilter(3))
 fringe=ImageChops.multiply(mask(im.crop(reg),205),expanded)
 rect=translate(fringe.getbbox(),x,y)
 rgba=im.crop(rect);rgba.putalpha(fringe.crop(translate(rect,-x,-y)))
 return dict(role=name,text=text,b=bounds,reg=reg,bb=rect,raw=rgba,
   mask=layer.crop(translate(bounds,-x,-y)),components=[b for b,q in keep],dust=amber,cores=[[(i+x,j+y) for i,j in ps] for b,ps in keep])
@lru_cache(2)
def labels(k):
 im=original(k)[0];c=wordcopy(k)
 fields=[]
 for lang,T,B in [('ot',[404,787,632,821],[70,821,970,901]),('nt',[404,921,632,955],[70,955,979 if k=="w090" else 970,1033])]:
  for name,region,text in [(lang+'-title',T,lang.upper()+' VERSE'),(lang,B,c[lang.upper()+'_VERSE_LINE'])]:
   f=srcfield(im,region,k,name,text);fields.append(f)
 return fields
def stamp(out,f,x,y):
 dx=x-f['b'][0];dy=y-f['b'][1]
 a,t,r,b=translate(f['bb'],dx,dy);raw=f['raw']
 out.paste(raw,(a,t),raw.getchannel('A'))
 return dict(role=f['role'],text=f['text'],src=f['b'],dst=translate(f['b'],dx,dy),
    window=f['reg'],mask=pixels(f['mask']),count=f['mask'].histogram()[255])
def spot(im,out,f,dst):
 def stripped(q,b):
  r=q.crop(b);return pixels(Image.composite(r,Image.new('RGB',r.size),f['mask']))
 return stripped(im,f['b'])==stripped(out,dst)
def ht(t):return t['b'][3]-t['b'][1]
def ledger(k):
 a,b,c,d=labels(k)
 return [b['b'][1]-a['b'][3],c['b'][1]-b['b'][3],d['b'][1]-c['b'][3]]
def options(k,n):
 a,b=labels(k)[n:n+2];w=width(b);h=ht(b);hw=width(a);hh=ht(a)
 gap=b['b'][1]-a['b'][3]
 inside=[]
 # Candidate label inside the blank next to either line. Scored by
 # earliest reading position, actual clearance and retained original centre.
 for y in range(0,h-hh+1):
  row=b['mask'].crop((0,max(0,y-gap-2),w,min(h,y+hh+gap+2))).getbbox()
  if not row:continue
  for side in 'LR':
   start=max(75,85+hw+max(gap+3,17)-row[0]) if side=='L' else 75
   end=min(961-w,951-hw-max(gap+3,17)-row[2]) if side=='R' else 961-w
   if end<start:continue
   left=max(start,min(end,b['b'][0]))
   x=85 if side=='L' else 951-hw
   inside.append((abs(left-b['b'][0])+2*(side=='R')+abs(y-5)/3,x,y,left,side,start,end))
 return sorted(inside)
if __name__=='__main__':
 counts=Counter()
 for k in simple+more+joins:
  f=labels(k)
  for j,q in enumerate(f):
   x,y,r,b=q['reg'];a,t,u,d=q['b']
   if min(a-x,t-y,r-u,b-d)<1:print('edge',k,j,q['b'])
  l,r=options(k,0),options(k,2);counts[(bool(l),bool(r))]+=1
  if k in simple:print(k,ledger(k),[q['b'] for q in f],*[opt[:1] for opt in (l,r)])
 print(counts)
