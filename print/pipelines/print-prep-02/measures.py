"""Measure the four retained columns with both bounding boxes and dark ink."""
from retained import *
from itertools import combinations
def group(t,k):
 n=t['role']
 if k=='w003':
  if n.startswith('ot-'):return 'O' if n=='ot-heading' else 'o'
  if n.startswith('nt-'):return 'N' if n=='nt-heading' else 'n'
  return ('H' if n.startswith('left') else 'G')+next(ch for x,ch in [('heading','0'),('script','1'),('translit','2'),('refs','3')] if x in n)
 if n.startswith(('v1.','v3.')):
  return ('O' if n[1]=='1' else 'N') if n.endswith('.0.0') else ('o' if n[1]=='1' else 'n')
 return next(ch for x,ch in [('hebrew','H0'),('greek','G0'),('HEBREW_TRANSLIT','H2'),('GREEK_TRANSLIT','G2'),('HEBREW','H1'),('GREEK','G1'),('OT','H3'),('NT','G3')] if n.startswith(x))
def measure(k):
 src=v.master(k);old=c.cropprint(c.print_fit(src))
 path=D/'run01'
 out=rgb(path/'native'/(k+'.png'));tr=rgb(path/'trim'/(k+'.png'))
 z=read(path/'checks'/(k+'.json'))
 rows=[]
 for unit,f,a,b in [('native',list,src,out),('print',v.trimbox,old,tr)]:
  def gap(t,left,right,m):
   boxes=lambda tags:[f(q[t]) for q in z['fields'] if group(q,k) in tags]
   p=boxes(left);r=boxes(right)
   def ink(boxes):
    pts=[]
    for box in boxes:
     l,y,rr,h=box
     pts.extend((l+n%(rr-l),y+n//(rr-l)) for n,vv in enumerate(m.getchannel('R').crop(box).tobytes()) if vv<105)
    ok(pts)
    return pts
   def profiles(pts):
    table={}
    for x,y in pts:
     lo,hi=table.get(x,(y,y));table[x]=(min(lo,y),max(hi,y))
    return table
   lp=profiles(ink(p));rp=profiles(ink(r))
   distance=min(max(abs(x-y)-1,c-d-1,e-h-1) for x,(e,d) in lp.items() for y,(c,h) in rp.items())
   return (min(v.gaps(u,w) for u in p for w in r),distance)
  roles=[(['O'],['o'],'OT heading'),(['O','o'],['N','n'],'Verse blocks'),(['N'],['n'],'NT heading'),(['n'],['H0','G0'],'NT to languages')]
  for name,code in [('Hebrew','H'),('Greek','G')]:
   for i,s in enumerate(['heading to letters','letters to transliteration','transliteration to references']):
    roles.append(([code+str(i)],[code+str(i+1)],name+' '+s))
  for left,right,tag in roles:
   before=gap('src',left,right,a);after=gap('dst',left,right,b)
   rows.append([k,v.edition[k]['label'],unit,tag,before[0],after[0],before[1],after[1]])
 return rows
if __name__=='__main__':
 allrows=sum([measure(k) for k in K],[])
 for k in K:
  print(k,[(r[3],r[4:]) for r in allrows if r[0]==k and r[2]=='print' and (r[4]>r[5] or r[6]>r[7])])
 with (D/'clearance-review.csv').open('w',newline='') as file:
  out=csv.writer(file);out.writerow(['Card','Name','Grid','Pair','Original boxes','Retained boxes','Original dark profiles','Retained dark profiles']);out.writerows(allrows)
