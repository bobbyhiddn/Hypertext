"""Coordinates of whitespace between intact verse runs. Each logical row has a source range."""
from base import *
# OT + NT. First fragment in each heading is the address. The em dash stays with the quotation.
bounds={
'w003':(
 [(81,826,274,862),(274,826,683,861),(683,826,950,862),(369,861,658,898)],
 [(78,961,246,1005),(246,961,547,1005),(547,961,962,1005)]),
'w004':(
 [(81,826,276,861),(276,826,667,861),(667,826,950,861),(273,861,750,898)],
 [(78,961,284,1005),(284,961,614,1005),(614,961,962,1005)]),
'w008':(
 [(81,826,272,863),(272,826,605,863),(605,826,950,863),(476,863,626,898)],
 [(78,961,354,1005),(354,961,589,1005),(589,961,962,1005)])}
def proof():
 allrows=Image.new('RGB',(1000,3*259),'#fff8e7')
 for j,k in enumerate(keys[:-1]):
  im,old,z,c=load(k)
  for i,rs in enumerate(bounds[k]):
   used=Image.new('L',im.size)
   datum=[]
   for m,b in enumerate(rs):
    raw=im.crop(b)
    ink=rect_of(raw,145)
    q=translate(ink,*b[:2])
    allrows.paste(im.crop(q),(10+i*503,259*j+15+58*m))
    datum.append([q,q[2]-q[0],q[3]-q[1]])
    used.paste(255,b)
   print(k,i,datum)
   full=(81,826,950,898) if i==0 else (78,961,962,1005)
   mask=im.crop(full).getchannel('R').point(lambda c:255 if c<145 else 0)
   if i==0 and k=='w008':used.paste(255,(406,863,476,898))
   left=ImageChops.subtract(mask,used.crop(full))
   print('remaining',left.getbbox(),left.histogram()[-1])
 allrows.save('work/sources.png')
if __name__=='__main__':proof()
