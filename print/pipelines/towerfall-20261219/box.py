from tower import *
# The four walls use each image's own folds. Angles are counterclockwise in flat uploads.
sheets={
 'Top': ('top',(3600,3000),(282,894,2706,3318),(296,906,2094,2704)),
 'Bottom': ('bottom',(3600,3000),(323,937,2663,3277),(326,940,2060,2674)),
 'Outside': ('mask',(3525,4725),(751,1336,2189,2774),(1043,1628,3091,3676))}
details=[]
def turn(im,ang):
 return im.transpose({90:T.ROTATE_90,180:T.ROTATE_180,270:T.ROTATE_270}[ang]) if ang else im
def put(parent,piece,x,y,angle=0):
 piece=turn(piece,angle);parent.paste(piece,(x,y))
def fan(im,x,y):
 for k,rot,dx,dy in [('w001',13,-174,13),('w002',-13,174,13),('l002',0,0,-10)]:
  card=I.open(K/inv[k]['PNG file']).convert('RGB').crop((38,38,788,1088)).resize((215,301),lan)
  mask=I.new('L',card.size)
  ImageDraw.Draw(mask).rounded_rectangle((0,0,214,300),radius=15,fill=255)
  card.putalpha(mask)
  v=card.rotate(rot,I.Resampling.BICUBIC,expand=True);l=x+dx-v.width//2;t=y+dy-v.height//2
  s=I.new('L',im.size);s.paste(v.getchannel('A'),(l+4,t+8))
  im.paste('#000008',(0,0,*im.size),s.filter(ImageFilter.GaussianBlur(11)).point(lambda p:int(p*.84)))
  im.paste(v,(l,t),v)
def reverse():
 w,h=1120,1726
 im=faceplate(0,w,h);cx=w//2
 # Preserve the master surround. Use the quiet center for the contents.
 mount(im,ocean(0,790,839),165,444,33)
 mid(im,crown(0,531),cx,388,10)
 ink(im,cx,514,'Keep the Word or use its power?',48,'b',light[0],limit=760)
 ink(im,cx,601,'Match the shared Lot to write a Page.',42,'r',light[0],limit=764)
 ink(im,cx,660,'Match a Portion to earn Letters.',42,'r',light[0],limit=760)
 fan(im,cx,872)
 # The silver and gold card samples are representative illustrations.
 mid(im,crown(0,533,False),cx,1159,12)
 ink(im,cx,1273,'2–6 PLAYERS',40,'s',light[0],5,545)
 ink(im,cx,1345,'90 Words    /    30 Lots',40,'b',light[0],0,452)
 ink(im,cx,1411,'Two Tarot Folios',37,'i',metal[0],0,341)
 return im
def woven(n,w,h):
 q=ocean(n,w,h)
 for y in [81,h-81]:
  mid(q,rail(n,w-151,31),w//2,y,5)
 for xx in [69,w-69]:
  mid(q,rail(n,h-138,26).transpose(T.ROTATE_90),xx,h//2,5)
 for a in [0,1]:
  for b in [0,1]:
   mark=scaled(back(n).crop((16,16,173,171)),131)
   if a:mark=ImageOps.mirror(mark)
   if b:mark=ImageOps.flip(mark)
   mid(q,mark,w-112 if a else 112,h-116 if b else 116,14)
 return q
def shelf(n,w,h,role):
 q=woven(n,w,h)
 cx=w//2;cy=h//2
 if role=='lid':
  if w>1430:
   # Both wordmarks read left to right along the long edge.
   mid(q,crown(n,588),cx-452,cy,11);mid(q,crown(n,588,False),cx+452,cy,11)
   mid(q,seal(n,286),cx,cy,20)
   for y in (cy-162,cy+162):mid(q,knot(n,403),cx,y,5)
  else:
   mid(q,crown(n,592),cx,cy-76,11);mid(q,crown(n,535,False),cx,cy+73,11)
   for x in (cx-412,cx+412):mid(q,seal(n,153),x,cy,9)
 elif role=='base':
  if w>1430:
   mid(q,seal(n,332),cx,cy,17)
   for x,key in [(cx-457,'Words'),(cx+457,'Lots')]:
    mid(q,knot(n,333),x,cy-109,4)
    ink(q,x,cy,('90 WORDS' if key=='Words' else '30 LOTS'),57,'b',light[n],4,424)
    mid(q,knot(n,333),x,cy+109,4)
  else:
   mid(q,seal(n,170),cx,cy,14)
   for x,v in [(cx-269,'REVEAL'),(cx+269,'ACTIVATE')]:
    ink(q,x,cy,v if n==0 else ('RECORD' if x<cx else 'END'),42,'s',light[n],3,293)
   for y in (cy-133,cy+133):mid(q,knot(n,435),cx,y,5)
 return q
def inner(w,h,kind):
 q=woven(1,w,h)
 if w>1040:
  # Repeated circuit seals flank an unprinted stripe of texture. No message crosses the ribbon.
  for x in [w//4,w-w//4]:
   mid(q,seal(1,212),x,h//2,12)
   for y in [152,h-152]:mid(q,knot(1,291),x,y,6)
  q.paste(ocean(1,208,h),(w//2-104,0))
 else:
  mid(q,crown(1,515,kind=='north'),w//2,h//2,12)
  for y in [156,h-156]:mid(q,knot(1,363),w//2,y,4)
 return q
def pieces(tag):
 file,size,xx,yy=sheets[tag]
 x0,x1,x2,x3=xx;y0,y1,y2,y3=yy
 front=tag=='Top';insert=tag=='Outside'
 w=x2-x1;h=y2-y1
 im=ocean(1 if insert else 0,*size)
 cen=tray() if insert else faceplate(0,h,w) if front else reverse()
 assert turn(cen,0 if insert else 90).size==(w,h)
 put(im,cen,x1,y1,0 if insert else 90)
 layout=[['north',x1,y0,w,y1-y0,180],['east',x2,y1,h,x3-x2,90],['south',x1,y2,w,y3-y2,0],['west',x0,y1,h,x1-x0,270]]
 for name,x,y,ww,hh,angle in layout:
  side=inner(ww,hh,name) if insert else shelf(int(not front and name in ['west','south']),ww,hh,'lid' if front else 'base')
  ang=angle if front else (angle+180)%360
  put(im,side,x,y,ang)
  details.append([tag,name,x,y,ww,hh,ang])
  if insert and name in ['north','south']:
   mid(im,rail(1,667,28),1762,986 if name=='north' else 3732,5)
  if insert and name in ['east','west']:
   for my in [1974,2745]:mid(im,rail(1,591,27).transpose(T.ROTATE_90),2830 if name=='east' else 695,my,5)
 return im

