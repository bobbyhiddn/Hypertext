"""Diagnostic strips. Never a card face. Every ink pixel is a native sample."""
from verify3 import *
from PIL import ImageFilter
paper=(250,233,199)
def extracts(k,n,z):
 im=get(k,True)
 report,masks=validate(k,n,z)
 f=1+n/100
 a,t,r,b=z['heading']
 crop=im.crop((a,t,r,b))
 # The heading is an untouched copy of lettering. Mask only surrounding paper.
 mask=Image.new('L',crop.size)
 for q in components(crop.convert('L'),157):
  if height(bb(q))>=10:ImageDraw.Draw(mask).point(q,fill=255)
 assert all(mask.getpixel((x,y)) for x in range(crop.width) for y in range(crop.height) if crop.getpixel((x,y))[0]<94)
 crop.putalpha(mask.filter(ImageFilter.MaxFilter(3)))
 yield crop,518-crop.width*f/2,z['heading_y'],f
 other=[Image.new('L',im.size) for _ in masks]
 for i,m in enumerate(masks):
  for j,mask in enumerate(masks):
   if j!=i:other[i]=ImageChops.lighter(other[i],mask)
 for j,ix,l,t,r,b,X,Y in z['dest']:
  rect=l-1,t-1,r+1,b+1
  rgb=im.crop(rect)
  ink=masks[ix].crop(rect)
  guard=ImageChops.subtract(ink.filter(ImageFilter.MaxFilter(3)),other[ix].crop(rect))
  assert ImageChops.subtract(ink,guard).getbbox() is None
  # At the original lower rule, exclude just the gold outside the letter.
  # Count all source ink including doubtful pixels in geometry above.
  if k in ('w056','w021') and b>=770:
   for yy in range(guard.height):
    if t+yy-1<770:continue
    for xx in range(guard.width):
     red,green,blue=rgb.getpixel((xx,yy))
     if guard.getpixel((xx,yy)) and red>=130 and red-blue>=65:
      guard.putpixel((xx,yy),0)
   assert all(guard.getpixel((x,y)) for y in range(rgb.height) for x in range(rgb.width)
    if ink.getpixel((x,y)) and (rgb.getpixel((x,y))[0]<130 or rgb.getpixel((x,y))[0]-rgb.getpixel((x,y))[2]<65))
  rgb.putalpha(guard)
  yield rgb,X-f,Y-f,f
def strip(k,n,z):
 a,b=z['area'];vis=Image.new('RGB',(914,b-a),paper)
 for rgb,X,Y,f in extracts(k,n,z):
  pic=rgb.resize((round(rgb.width*f),round(rgb.height*f)),Image.Resampling.LANCZOS)
  vis.paste(pic,(round(X-61),round(Y-a)),pic if pic.mode=='RGBA' else None)
 return vis
def atlas():
 lst=[(k,s,q) for k,v in new.items() for s,q in v.items()]
 view=Image.new('RGB',(1870,230*7),'#f8f5f0')
 for j,(k,s,z) in enumerate(lst):
  x=j//7*935+8;y=j%7*230
  ImageDraw.Draw(view).text((x+12,y+1),k+'    '+cards[k]['label']+'     +'+s+'%',fill='#142c4a')
  view.paste(strip(k,int(s),z),(x,y+18))
 view.save('new-lines.png')
if __name__=='__main__':atlas()
