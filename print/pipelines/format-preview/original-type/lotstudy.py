from body import *
groupBoxes={'l001':[(108,703,508,736),(545,703,656,736)],'l015':[(103,702,450,733),(468,702,657,733)],'l016':[(100,655,367,694),(378,655,654,694)],'l026':[(100,627,512,655),(548,599,648,637)],'l030':[(97,614,396,652),(410,614,651,652)]}
def slot_rect(k,im):
 e=657 if k=='l027' else 622
 return ink(im,[99,510,659,e],125)
def splitlot(k,im):
 b=slot_rect(k,im);g=gaps(im,b)
 return b,g
if __name__=='__main__':
 for k in lots:
  im=get(k)
  if k in groupBoxes:
   print(k,'group',[(b,ink(im,b)) for b in groupBoxes[k]])
  else:
   b,g=splitlot(k,im)
   print(k,b,[(a,r) for a,r in g if 270<a<465], 'row',ink(im,[99,566,659,594]),'background',groups(im,(100,655,655,775),110))
def value_strip(im,k,f):
 (top,spaces),(lo,_)=ribbon(k,im)
 a,b=max([(i,j) for i,j in spaces if 415<i<448],key=lambda z:z[1]-z[0])
 assert b-a>6
 # Separate the label and number at the blank immediately before the point value.
 spans_=[ink(im,(top[0],top[1],a,top[3]),116,True),ink(im,(b,top[1],top[2],top[3]),116,True),lo]
 assert all(width(q)*f<=499 for q in spans_)
 y0,y1=(218,322) if k!='l027' else (211,325)
 if k not in ('l027','l028'):y0=215;y1=327
 if k=='l028':y0=214;y1=325
 H=y1-y0
 ops=[copy([145,268,609,276],124,y0,507,H)]
 avail=(H-sum(height(q) for q in spans_)*f)/4
 y=y0+avail;rw=[]
 for q in spans_:
  rw.append(centered(q,377.5,y,f))
  y+=height(q)*f+avail
 return ops+rw,rw,avail
def group_tags(im,k,f):
 bs=[ink(im,r,124) for r in groupBoxes[k]]
 rects=[];vs=[]
 for q in bs:
  y=(q[1]+q[3]-height(q)*f)*.5
  x=min(center(q),655-width(q)*f/2)
  r=centered(grow(q),x,y-f,f);rects.append(r)
 assert rects[1][4]-rects[0][4]-rects[0][6]>4
 return rects,rects,''
def diagram(im,k,f):
 b,g=splitlot(k,im)
 # Separate between complete slot groups. Never cut a label, brace or operator.
 if k=='l027':g=[]
 poss=[(i,j) for i,j in g if 281<i<459]
 # Additional narrow gaps are allowed only when they are free across the entire diagram.
 if not poss and k!='l027':
  blank=[not n for n in dark(im.crop(b),160).getprojection()[0]]
  poss=[(s+b[0],e+b[0]) for s,e in spans(blank) if e-s>=2 and 291<s+b[0]<453]
 if poss:
  l,r=min(poss,key=lambda a:abs(a[0]-378))
  a1=ink(im,[b[0],b[1],l,b[3]],130)
  a2=ink(im,[r,b[1],b[2],b[3]],130)
  H=height(a1)*f+height(a2)*f
  y0=488;extra=max(0,ceil(y0+H+16-656))
  if extra<=79:
   ops=[copy([61,494,694,509],61,494,633,extra+140)]
   ops.extend(copy([100,620,652,651],95,u,566,min(34,634+extra-u)) for u in range(494,634+extra,34))
   ops.append(crop([61,634,694,672+int(k=='l028')],61,634+extra))
   rows=[centered(grow(a1),378,y0+4,f),centered(grow(a2),378,y0+11+height(a1)*f,f)]
   return ops+rows,rows,''
 # Show the full ink at the target even if the printed line is too long.
 rb=grow(b)
 newtop=568-.5*height(rb)*f if k!='l027' else 571-.5*height(rb)*f
 gauge=centered(rb,378,newtop,f)
 return [gauge],[gauge],'diagram'
def lot(k,im,f):
 ops,rw,space=value_strip(im,k,f)
 add,tag,why=(group_tags if k in groupBoxes else diagram)(im,k,f)
 if space<2:why=why or 'ribbon'
 if k=='l019':why=why or 'symbols'
 return dict(op=ops+add,reason=why,base=[height(q) for q in rw],cuts=[],extra=0,need=0,space=space,lines=len(tag),body=rw+tag,area=[210,744])
