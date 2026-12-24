from tower import *
from math import pi,cos,sin,hypot
import unicodedata as ud
out=D/'Pieces'
names=['Hebrew','Greek']
letters=['אבגדהוזחטיכלמנסעפצקרשת','ΑΒΓΔΕΖΗΘΙΚΛΜΝΞΟΠΡΣΤΥΦΧΨΩ']
labels=['Aleph Bet Gimel Dalet He Vav Zayin Het Tet Yod Kaf Lamed Mem Nun Samekh Ayin Pe Tsadi Qof Resh Shin Tav'.split(),
'Alpha Beta Gamma Delta Epsilon Zeta Eta Theta Iota Kappa Lambda Mu Nu Xi Omicron Pi Rho Sigma Tau Upsilon Phi Chi Psi Omega'.split()]
final=dict(zip('כמנפצ','ךםןףץ'))
def pair(n,c):return final.get(c,c) if n==0 else ('σς' if c=='Σ' else c.lower())
# Vector ornaments drawn for these pieces alone. 4x raster, then area reduction to 300 ppi.
S=4
pal=[['#492502','#c28a36','#fff4aa','#ab650f','#fae38a','#67400d'],['#27453f','#8bb7ac','#f3ffff','#788f8d','#ffffff','#3d605b']]
dark=['#081832','#013b31'];shine=['#ffe89e','#edffff']
def grad(n,w,h):
 a=I.new('RGB',(1,6));a.putdata([I.new('RGB',(1,1),t).getpixel((0,0)) for t in pal[n]])
 return a.resize((w,h),I.Resampling.BICUBIC)
def xy(pt):return tuple(round(q*S) for q in pt)
def circle(d,x,y,r,col,t=0):
 b=xy((x-r,y-r))+xy((x+r,y+r))
 if t:d.ellipse(b,outline=col,width=max(1,round(S*t)))
 else:d.ellipse(b,fill=col)
def vine(d,x,y,r,a,n,k=10,w=6):
 u=x+r*cos(a);v=y+r*sin(a)
 def p(t,j):return xy((u+t*cos(a)-j*sin(a),v+t*sin(a)+j*cos(a)))
 for sign in [-1,1]:
  pts=[p(sign*(3+t*w),k*(t-.6)) for t in [0,1]]
  d.line(pts,pal[n][1],2*S)
  def end(t,b):return p(sign*(2+t*w+b),k*(t-.5)-b*.5)
  d.polygon([end(t,s*w*.48*sin(t*pi)) for s in (1,-1) for t in ([j/12 for j in range(13)] if s==1 else [j/12 for j in range(11,0,-1)])],fill=shine[n])
  d.line([end(.15,0),end(.74,0)],pal[n][1],S)
def coinbase(n,flip):
 im=grad(n,300*S,300*S)
 d=ImageDraw.Draw(im)
 circle(d,150,150,107,dark[n])
 for r,co,w in [(104,shine[n],1.4),(101,pal[n][1],1),(79,shine[n],1.5),(75,pal[n][1],2)]:circle(d,150,150,r,co,w)
 for i in range(32):
  a=2*pi*i/32
  if i%8==0:
   u,v=150+90*cos(a),150+90*sin(a)
   d.polygon([xy((u+9*cos(j*pi/2),v+9*sin(j*pi/2))) for j in range(4)],fill=shine[n])
   circle(d,u,v,3,dark[n])
  else:vine(d,150,150,90,a,n,k=13,w=6)
 if flip:
  circle(d,150,150,73,shine[n])
 else:
  circle(d,150,150,73,dark[n])
 for i in range(64):
  t=(i+.5)*pi/32
  circle(d,150+110*cos(t),150+110*sin(t),1.65,pal[n][0])
 return im
def glyph(im,n,c,flip):
 for z in range(123,63,-1):
  mask=I.new('L',(S*298,S*298));d=ImageDraw.Draw(mask)
  f=fnt(z*S,'b')
  d.text((8*S,15*S),c,font=f,fill=255,direction=None)
  mask=mask.crop(mask.getbbox())
  if math.hypot(*mask.size)<133*S and mask.height<=103*S:break
 assert math.hypot(*mask.size)<133*S,(c,z,mask.size)
 w,h=mask.size;x=(S*300-w)//2;y=(S*300-h)//2
 im.paste(pal[n][1] if flip else '#000916',(x+S,y+2*S,x+w+S,y+h+2*S),mask)
 if flip: im.paste(dark[n],(x,y,x+w,y+h),mask)
 else:
  fill=I.blend(grad(n,w,h),I.new('RGB',(w,h),shine[n]),.57)
  im.paste(fill,(x,y),mask)
 return z,round(hypot(w,h)/S/2,2)
def wreath():
 # Each ornamental band extends across and beyond both template cut lines.
 im=I.new('RGB',(375*S,900*S),dark[0])
 d=ImageDraw.Draw(im)
 d.rectangle((0,219*S,375*S,542*S),fill=dark[1])
 for n,y,r,num in [(1,377,93.75,20),(0,714,131.25,30)]:
  x=187.5
  for t in [-1,1]:
   for off,wid in [(15,2.1),(21,1.6),(28,1.3),(10,1.1)]:
    circle(d,x,y,r+t*off,pal[n][4] if off<20 else pal[n][1],wid)
  for k in range(num):
   a=2*k*pi/num
   if not n:
    vine(d,x,y,r,a,n,k=23,w=11)
    circle(d,x+r*cos(a+.095),y+r*sin(a+.095),2.8,shine[n])
   else:
    for t in [-1,1]:
     pts=[xy((x+(r+t*9*sin(2*pi*j/40))*cos(a+2*pi*j/40/num),y+(r+t*9*sin(2*pi*j/40))*sin(a+2*pi*j/40/num))) for j in range(41)]
     d.line(pts,pal[n][1] if t<0 else shine[n],width=4*S)
    circle(d,x+r*cos(a),y+r*sin(a),3.4,shine[n])
 for r in [39,50,65,70,81]:circle(d,187.5,114,r,shine[0],2)
 for j in range(18):
  a=j*pi/9
  circle(d,187.5+57*cos(a),114+57*sin(a),3.6,shine[0])
 d.polygon([xy((187.5+u,114+v))for u,v in [(-24,14),(0,-25),(24,14),(0,6)]],fill=shine[0])
 return im.resize((375,900),lan)
def write():
 rows=[]
 for n,name in enumerate(names):
  p=out/'Letters'/name;p.mkdir(parents=True,exist_ok=True)
  bg=[coinbase(n,b) for b in [0,1]]
  for j,(ch,label) in enumerate(zip(letters[n],labels[n]),1):
   files=[]
   for b,c in enumerate([ch,pair(n,ch)]):
    im=bg[b].copy();z,r=glyph(im,n,c,b)
    f=p/('%s%02d-%s-%s.png'%(name[0],j,label,['Face','Back'][b]))
    im.resize((300,300),lan).save(f,dpi=(300,300))
    files.append(dict(code=[ud.name(t) for t in c],glyph=c,px=z,radius=r,file=str(f.relative_to(out)),sha256=sha(f)))
   rows.append(dict(number=j,language=name,name=label,files=files))
 assert len(rows)==46
 (C/'coins.json').write_text(json.dumps(rows,ensure_ascii=False,indent=1))
 p=out/'Wreaths';p.mkdir(exist_ok=True)
 wreath().save(p/'Both-Rings.png',dpi=(300,300))
 print('pieces',len(rows),max(i['radius'] for r in rows for i in r['files']))
if __name__=='__main__':write()
