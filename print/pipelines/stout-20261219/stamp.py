from bindery import *
def window(im,box,n,r):
 x,y,w,h=box
 d=ImageDraw.Draw(im)
 for o,c,t in [(27,brass,2),(16,pale,5),(7,gold,2),(1,deep,3)]:
  pts=[(x-o,y+h+o)]+[(x-o+u,y+v-o) for u,v in patharc(w+2*o,r+o,r+o)]+[(x+w+o,y+h+o),(x-o,y+h+o)]
  line(d,pts,c,t)
 m=I.new('L',(w,h));q=ImageDraw.Draw(m)
 q.polygon([(0,h)]+patharc(w,r,r)+[(w,h)],255)
 a=ImageOps.fit(scene(n),(w,h),method=lan)
 im.paste(a,(x,y),m)
 for s in [-1,1]:
  u=x+(w if s==1 else 0)
  for v in [y+r,y+h+14]:
   line(d,[(u,v),(u+s*42,v)],gold,5);gem(d,u+s*41,v,7,pale)
  line(d,[(u+s*33,y+r),(u+s*33,y+h+14)],brass,4)
  if h-r>94:
   star(d,u+s*33,y+(h+r)//2,16,pale)
 line(d,[(x-55,y+h+25),(x+w+55,y+h+25)],pale,3)
def medallion(d,x,y,r):
 for R,c,t in [(r,brass,3),(r-9,gold,2),(r*.57,brass,3)]:
  d.ellipse((x-R,y-R,x+R,y+R),outline=c,width=t)
 for j in range(32):
  a=pi*j/16
  dot(d,x+r*.79*cos(a),y+r*.79*sin(a),3 if not j%4 else 1,pale)
 for j in [0,pi/2,pi,3*pi/2]:gem(d,x+r*cos(j),y+r*sin(j),7,gold)
 star(d,x,y,r*.73,pale)
def book(d,x,y,s):
 for sign in [-1,1]:
  for j in (2,1,0):
   pts=[(x+sign*t*s,y+s*(j*.105-.16*sin(t*pi)-.12*t)) for t in [i/30 for i in range(31)]]
   line(d,pts,brass if j else pale,4)
   if j==0:
    line(d,[(u,v-.54*s) for u,v in pts],pale,4)
    for u,v in [pts[0],pts[-1]]:line(d,[(u,v),(u,v-.54*s)],pale,4)
 star(d,x,y-s*1.02,s*.33)
def portal(im,w,h,y,n,r):
 x=(im.width-w)//2
 window(im,(x,y,w,h),n,r)
 d=ImageDraw.Draw(im)
 for s in (-1,1):
  a=x if s<0 else x+w
  for j in range(3):
   u=a+s*(64+15*j)
   line(d,[(u,y+h-15),(u,y+r+44+j*29)],brass,2)
  gem(d,a+s*64,y+r+44,5,gold)
def lid():
 im=cloth(1812,1188);d=ImageDraw.Draw(im);dust(im,700);frame(im,43)
 x=906
 label(im,(x,148),'BABEL   /   ALPHA',43,'s',pale,12)
 for s in [1,-1]:
  line(d,[(x+s*288,148),(x+s*540,148)],gold,2);star(d,x+s*555,148,14)
 label(im,(x,324),'Hypertext',268,'b',track=2,lim=1390,foil=True)
 for s in [1,-1]:
  xx=x+s*727;medallion(d,xx,337,68)
  for k in [1,-1]:
   line(d,[(xx,337+k*93),(xx,337+k*121)],brass,3);dot(d,xx,337+k*124,4)
 for i in range(39):
  a=(i-19)*.073; l=20+15*(i%2)+14*(i%3==1)
  u=x+704*sin(a);v=728-206*cos(a)
  line(d,[(u,v),(u+l*sin(a),v-l*cos(a))],gold if i%2 else brass,3)
 portal(im,1340,392,564,2,167)
 for s in [-1,1]:
  xx=x+s*784
  star(d,xx,697,29);dot(d,xx,630,5,pale)
  line(d,[(xx,545),(xx,607)],gold,2)
  spray(d,xx,939,-pi/2,152,-s)
 label(im,(x,1059),'A game of Scripture and strategy',58,'i',ivory,lim=1150)
 for s in [1,-1]:
  line(d,[(x+s*436,1059),(x+s*640,1059)],brass,3);gem(d,x+s*442,1059,8,pale)
 return im
def floor():
 im=cloth(853,1463,True);d=ImageDraw.Draw(im);dust(im,422)
 frame(im,36,True);x=426
 label(im,(x,141),'BABEL   /   ALPHA',29,'s',pale,7)
 label(im,(x,246),'Hypertext',131,foil=True)
 portal(im,498,244,353,1,93)
 for j in range(21):
  star(d,86+j*34,731,6 if j%2 else 11,brass)
 for y in [681,781]:line(d,[(64,y),(788,y)],brass,2)
 for sg in [-1,1]:
  spray(d,x+sg*109,994,-pi/2+sg*.62,167,sg)
 book(d,x,1000,94)
 label(im,(x,1100),'In the beginning',65,'i')
 label(im,(x,1183),'was the Word',71,'i')
 rule(d,x,1262,179,15)
 label(im,(x,1321),'JOHN 1:1',33,'s',pale,8)
 return im
if __name__=='__main__':
 a=lid();b=floor()
 sheet=I.new('RGB',(1444,790),'#dac9aa')
 sheet.paste(a.resize((966,633),lan),(8,76));sheet.paste(b.resize((451,774),lan),(985,8))
 sheet.save(C/'direction.jpg',quality=94)

