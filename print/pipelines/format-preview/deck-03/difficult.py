from hard_words import *
from mapping import extract
from copy import deepcopy
from lot_batch import verify
def push(k,g,v,directory):
 out,trim,z=render(k,g,v,30)
 im,pr=original(k)
 require(not issues(z['audit']),k,'contrast')
 require(min(z['gaps'])>=4)
 require(not ImageChops.difference(im,out).crop((0,1030,1024,1536)).getbbox())
 require(not ImageChops.difference(pr,trim).crop((0,705,750,1050)).getbbox())
 proof=[]
 for title,quote in zip((z['fields'][0],z['fields'][2]),(z['fields'][1],None)):
  # Remove the tag before measuring so it cannot count as a neighbor of itself.
  ot=quote is not None
  region=quote['dst'] if ot else [78,954,957,1032]
  h=title['dst']
  src=title['src']
  org=[79,820,955,901] if ot else [78,954,957,1028]
  q=boxof(im,org,145)
  for img,scale,func in ((out,'native',list),(trim,'print',trimbox)):
   visible=img.copy()
   area=func([h[0]-10,h[1]-6,h[2]+10,h[3]+3])
   visible.paste((255,255,255),tuple(area))
   # Restrict to the actual quote. Ignore gold rails and the outside trim.
   ln=func(region);bb=func(h)
   if not ot:ln[3]=func([0,0,1,1029])[3]
   oldgap=func(q)[1]-func(src)[3]
   distance=gap_ink(visible,ln,bb,125)
   require(distance>=oldgap,k,scale,ot,distance,oldgap)
   proof.append([title['role'],scale,distance,oldgap])
 z['measured_labels']=proof
 tag=f'{k}-{g}{v}'
 write(directory/(tag+'.json'),z)
 out.save(directory/(tag+'-native.png'),compress_level=2)
 trim.save(directory/(tag+'.png'),dpi=(300,300))
 if g==15 and v=='D':pr.save(directory/(k+'-original.png'),dpi=(300,300))
 return z
def made(d):
 d.mkdir()
 for k in ['w013','w023']:
  for g in [15,20]:
   for v in 'DEF':
    z=push(k,g,v,d);print(k,g,v,min(z['gaps']),z['measured_labels'] if g==15 and v=='D' else '')
if __name__=='__main__':made(Path(sys.argv[1]))
