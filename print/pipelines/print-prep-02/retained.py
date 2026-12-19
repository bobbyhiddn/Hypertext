"""Report literal source and retained sample distances. Preserve the review prints."""
from edition import *
def distances(k,z):
 fields=z['fields'];out=[]
 def tag(q):
  n=q['role']
  if k=='w003':
   if n.startswith('ot-'):return 0 if n=='ot-heading' else 1
   if n.startswith('nt-'):return 2 if n=='nt-heading' else 3
   return 4 if n.startswith('left') else 5
  if n.startswith(('v1.','v3.')):return int(n[1])-(1 if n.endswith('.0.0') else 0)
  return 4 if n.startswith(('hebrew','HEBREW','OT')) else 5
 for unit,fn in [('native',list),('paper',c.trimbox)]:
  def spans(group,which):
   return [fn(s[which]) for s in fields if tag(s)==group]
  for i,j,title in [(0,1,'OT heading to citation or verse'),(1,2,'verse blocks'),(2,3,'NT heading to citation or verse'),(3,4,'NT to notes')]:
   def delta(t):
    a=spans(i,t);b=spans(j,t)
    if j==4:b+=spans(5,t)
    return min(v.gaps(x,y) for x in a for y in b)
   out.append((k,unit,title,delta('src'),delta('dst')))
  for g,p in [(4,'Hebrew'),(5,'Greek')]:
   a,b=spans(g,'src'),spans(g,'dst')
   n=2 if g==4 else 1
   for j,title in enumerate(['label to letters','letters to transliteration','transliteration to list'],n):
    def distance(vals):return vals[j][1]-max(t[3] for t in (vals[:j] if j==n else [vals[j-1]]))
    out.append((k,unit,p+' '+title,distance(a),distance(b)))
 return out
if __name__=='__main__':
 rows0=sum([distances(k,read(D/'run01/checks'/(k+'.json'))) for k in K],[])
 print('differences',len([1 for z in rows0 if z[-1]<z[-2]]))
 print([z for z in rows0 if z[-1]<z[-2]])
 with (D/'sample-clearance.csv').open('w',newline='') as f:
  a=csv.writer(f);a.writerow(['ID','Grid','Compared ink rectangles','Prior pixels','Proof pixels']);a.writerows(rows0)
