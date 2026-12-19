import ink04 as b,source
from copy import deepcopy
k='w021';b.DATA[k]=source.load(k)
s=b.source(k);M=b.make(1,k)
ns=M['lines'][1][-1]
print('ids',ns,'bounds',[M['boxes'][n]for n in ns])
for dy in [0,1,-1,2,-2,3,-3]:
 for dx in [0,1,-1,2,-2,3,-3]:
  m=deepcopy(M)
  for n in ns:
   x,y=m['coords'][n];m['coords'][n]=[x+dx,y+dy]
   m['boxes'][n]=[x+v for x,v in zip(m['boxes'][n],[dx,dy]*2)]
  if b.check(m)[1]:continue
  try:im,tr,z=b.verify(s,m)
  except AssertionError:continue
  errs=b.q.c.issues(z['contrast'])
  if not errs:
   print('PASS',dx,dy,[r for r in z['contrast']if r['role'] in ('v1.3.1','v1.3.2','v1.3.3')])
   if all(a['print'][1]>=a['print'][0] for a in z['contrast'] if a['role'] in ('v1.3.1','v1.3.2','v1.3.3')):quit()
