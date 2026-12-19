from source import *
def spans(t):
 return [(a[0][0],a[-1][0]+1) for yes,g in itertools.groupby(enumerate(t),lambda z:bool(z[1])) if yes for a in [list(g)]]
def show(im,rect=(85,0,670,1050),t=115,invert=False):
 x,y,X,Y=rect
 c=im.crop(rect).convert('L')
 m=c.point(lambda a:255 if (a>t if invert else a<t) else 0)
 rows=m.getprojection()[1]
 print('spans',[(i+y,j+y) for i,j in spans(rows)])
 for A,B in spans(rows):
  if rect[1]==0:continue
  b=m.crop((0,A,c.width,B)).getbbox();u,v=spans(m.crop((0,A,c.width,B)).getprojection()[0])[0];print((A+y,B+y),(b[0]+x,b[2]+x),sum(1 for u,v in spans(m.crop((0,A,c.width,B)).getprojection()[0]) if v-u>2))
 if 0<y<500 and not invert:
  for i in range(c.height):
   r=m.crop((0,i,c.width,i+1))
   print(i+y,r.histogram()[255],''.join(' .:-=+*xX#'[int(q/26)] for q in r.resize((112,1),Image.Resampling.BOX).getdata()))
if __name__=='__main__':
 a=Image.new("RGB",(1500,2*370+180),'white')
 for i,k in enumerate(('w003','w004','l002','l027','l001','l016')):
  c=get(k); print(k)
  if i<2:
   show(c);show(c,(85,448,673,528)); a.paste(c.crop((0,403,750,583)),(i*750,0))
  else:
   show(c,(128,212,622,322),134,True);show(c,(90,508,658,740)); x=i%2*750;y=180+(i//2-1)*370
   a.paste(c.crop((0,201,750,336)),(x,y)); a.paste(c.crop((0,510,750,745)),(x,y+135))
 a.save(out/'samples.png')
