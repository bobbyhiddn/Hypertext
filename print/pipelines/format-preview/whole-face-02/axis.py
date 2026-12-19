from common import *
from scan_lots import marks
def bands(im,x=98,r=936,y=683,b=1126):
 m=dark(im.crop((x,y,r,b)),138)
 return [(a+y,z+y) for a,z in spans(m.getprojection()[1])]
def parts(im,rect,edge=138):
 x,y,r,b=rect
 return [[x+a,y+t,x+R,y+B] for p in components(im.crop(rect).convert('L'),edge) for a,t,R,B in [bb(p)] if len(p)>3]
def overview():
 ks=['l019','l024','l027','l029','l001','l015','l016','l026','l030']
 pic=Image.new('RGB',(1792,5*465),'#ffffff')
 for i,k in enumerate(ks):
  im=source(k);y0=685
  if k=='l015':y0=701
  x=i%2*896;y=i//2*465
  ImageDraw.Draw(pic).text((x+7,y+1),k+'  y='+str(y0),fill='black')
  pic.paste(im.crop((70,y0,966,y0+442)),(x,y+18))
  print(k,bands(im),marks(im,k))
  if k not in groupBoxes:
   print('corners',[(a,t,r,b) for a,t,r,b in parts(im,(90,704,942,957)) if r-a>35 or b-t>=32])
  else:
   print('captions',[(trim_to_native(b),ink(im,trim_to_native(b),124)) for b in groupBoxes[k]])
   print('braces',[(a,t,r,b) for a,t,r,b in parts(im,(97,704,940,1101)) if r-a>40 or b-t>=35])
 pic.save(here/'zones.png')
if __name__=='__main__':overview()
