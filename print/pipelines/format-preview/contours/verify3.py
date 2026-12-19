from fit3 import *
from math import floor,ceil
new=json.loads((home/'new.json').read_text())
def validate(k,n,z):
 im,d,pts=regions(k);f=1+n/100
 assert k==z['id'] and n==z['n']
 assert not d['edge'] and not d['cross']
 assert z['heading']==topbox(im)
 # Margins, spacing and independent corner, script and ornament checks
 assert z['need']<=z['space'] and z['area'][1]-z['area'][0]==115+z['need']
 assert len(z['baseline'])==len(z['lines'])
 assert z['area'][0]+2.999<=z['heading_y']
 assert len(set(map(tuple,z['lines'])))==len(z['lines'])
 used=defaultdict(set)
 for tag,a,b,cols in z['cuts']:
  assert b>a
  for l,r in cols:
   assert im.crop((l,a,r,b)).convert('L').getextrema()[0]>=141,(k,tag,a,b)
  shoulder=[]
  for x in range(71,965):
   if tag=='languages' and (497<=x<=539 or (x<497)!=(cols[0][0]<497)):continue
   if any(l<=x<r for l,r in cols):continue
   for y in range(a,b):
    red,g,blue=im.getpixel((x,y))
    if red<94 and red-blue<60:shoulder.append((x,y))
  assert not shoulder,(k,n,tag,shoulder[:5])
  for side in ['L','R']:
   if tag=='languages' and (side=='L')!=(cols[0][0]<497):continue
   for y in range(a,b):assert y not in used[side];used[side].add(y)
 assert len(used['L'])==len(used['R'])==z['need']
 assert min(z['baseline'])>z['heading_y']+height(z['heading'])*f
 seen=set();last=None;lines=defaultdict(list);src=[]
 masks=[Image.new('L',(1024,1536)) for row in pts]
 for j,r,l,t,R,b,X,Y in z['dest']:
  assert 79-.0001<=X and X+(R-l)*f<957.0001
  assert z['heading_y']+height(z['heading'])*f+4.9999<=Y and Y+(b-t)*f<=z['area'][1]-2.9999
  if last is not None:
   prev,row,x0,x1,end=last
   if row==r:assert l-x1>=6 and not any(x1<=x<l for x,y in pts[row])
   else:assert row+1==r
   if j==prev:assert X-end>=4.9999*f
   else:assert j==prev+1
  last=j,r,l,R,X+(R-l)*f
  run=[u for u in pts[r] if l<=u[0]<R]
  assert list(bb(run))==[l,t,R,b]
  assert not seen.intersection(run);seen.update(run)
  lines[j].extend((X+f*(x-l),Y+f*(y-t)) for x,y in run)
  ImageDraw.Draw(masks[r]).point(run,fill=255)
  src.append(run)
 assert set().union(*map(set,pts))==seen and sum(map(len,pts))==len(seen)
 # Audit all native body ink, including dots, independently from extraction.
 missed=[]
 for y in range(684,775):
  for x in range(65,968):
   red,gr,bl=im.getpixel((x,y))
   if red<79 and red-bl<58 and (x,y) not in seen:missed.append((x,y))
 assert not missed,(k,len(missed),missed[:5])
 # Neighbouring strokes: each ink square covers f by f, margins are edge to edge.
 clear=[]
 for j,A in lines.items():
  assert abs((min(x for x,y in A)+max(x for x,y in A)+f)/2-518)<.0001
  if j==0:continue
  B=lines[j-1];bottom=defaultdict(lambda:-1e4)
  for x,y in B:
   bottom[round(x*100)]=max(y+f,bottom[round(x*100)])
  sep=100
  for x,y in A:
   for dd in range(-4,5):
    for offset in (0,.5):
     xx=round((x+(dd+offset)*f)*100)
     if xx in bottom:sep=min(sep,y-bottom[xx])
  assert sep>=z['air']-.001 and sep<80,(k,n,j,sep)
  clear.append(round(sep,3))
 return dict(ink_pixels=len(seen),runs=len(src),row_gaps=clear),masks
if __name__=='__main__':
 result={}
 for k,b in new.items():
  result[k]={}
  for sn,z in b.items():
   test,masks=validate(k,int(sn),z)
   print(k,sn,test)
   result[k][sn]=test
 (home/'clears.json').write_text(json.dumps(result,indent=1))
