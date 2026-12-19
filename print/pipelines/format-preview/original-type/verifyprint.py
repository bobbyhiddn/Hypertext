from paper import *
from PIL import ImageStat
import subprocess
assert len(pages)==4
def pdfpic(n,dpi=300,crop=None):
 cmd=['pdftoppm','-singlefile','-r',str(dpi),'-f',str(n),'-l',str(n)]
 if crop:
  for arg,v in zip(['-x','-y','-W','-H'],crop):cmd.extend([arg,str(v)])
 im=Image.open(io.BytesIO(subprocess.check_output(cmd+[DOC])));im.load();return im
def at(n):return round(n*300/72)
def compare(a,b):
 return round(sum(ImageStat.Stat(ImageChops.difference(a,b)).mean)/3,3)
result=[];rulers=[]
contact=Image.new('RGB',(2*680,2*880),'white')
for j,ks in enumerate(pages):
 image=pdfpic(j+1)
 assert image.size==(2550,3300)
 contact.paste(image.resize((680,880),Image.Resampling.LANCZOS),(680*(j%2),880*(j//2)))
 x0,x1=100,700
 l=at(751)
 r=image.crop((75,l-5,725,l+6)).convert('L').point(lambda t:255*(t<115)).getbbox()
 assert abs(r[0]+75-x0)<=3 and abs(r[2]+75-x1)<=3,r
 rulers.append(r[2]-r[0])
 for m,k in enumerate(ks):
  y=at(132+315*m)
  for i,pct in enumerate(('','15','20')):
   x=100+800*i
   box=image.crop((x,y,x+750,y+1050))
   for xy in [(2,2),(747,2),(2,1047),(747,1047)]:
    assert max(box.getpixel(xy))<140,(k,pct,xy)
   for xy in [(-4,15),(753,25),(700,-5),(701,1054)]:assert min(image.getpixel((x+xy[0],y+xy[1])))>235,(k,xy)
   if i==0:orig=box
   # Top & foot must be identical. In particular, the cost and rarity stay printed.
   err=[compare(orig.crop(b),box.crop(b)) for b in [(0,0,750,119),(0,996,750,1050)]]
   assert max(err)<1,(k,pct,err)
   result.append([k,pct or 'Christmas',x,y,750,1050,err])
print('24 card rectangles',len(result),'2 inch rulings incl endpoint strokes',rulers)
contact.save(out/'paper.jpg',quality=93)
# Independently compare letters in the rendered file to the same native source fragments.
detail=[]
for j,ks in enumerate(pages):
 for row,k in enumerate(ks):
  for idx,pct in enumerate(('15','20'),1):
   p=plan[k][pct];x=100+800*idx;y=at(132+315*row)
   q=max(p['body'],key=lambda b:b[2]-b[0]) if k[0]=='w' else p['body'][0]
   a,b,r,s,X,Y,W,H=q
   assert abs(W/(r-a)-H/(s-b))<1e-8
   f=1+int(pct)/100
   assert abs(f-H/(s-b))<1e-8
   o1=round(4*(x+X));o2=round((132+315*row)*1200/72+4*Y)
   actual=pdfpic(j+1,1200,[o1,o2,round(4*W),round(4*H)])
   expected=get(k).crop((a,b,r,s)).resize(actual.size,Image.Resampling.BILINEAR)
   err=compare(expected,actual)
   detail.append([k,pct,actual.size,err])
   assert err<26,(k,pct,err)
print('high res',detail)
(out/'paper.json').write_text(json.dumps(dict(pages=len(pages),rectangles=result,rulers=rulers,high_resolution=detail),indent=1))
