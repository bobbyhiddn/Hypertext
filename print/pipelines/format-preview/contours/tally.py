"""Roll-up. Geometry applies to samples and envelopes only."""
from verify3 import *
from ribbon_check import study
from scan_lots import verify
def report():
 import re
 verify()
 allrows=[];totals=Counter()
 for row in checked:
  k=row['card'];sn=row['gain_percent'];n=int(sn);f=1+n/100
  prev=row['current_screen'];state='held';aspects=[]
  source=get(k,True);im=get(k)
  if k in new and sn in new[k]:
   z=new[k][sn];reason=z['reason']
   assert z==json.loads(json.dumps(find(k,n)))
   detail,_=validate(k,n,z)
   state='spacing'
   note=f"{len(z['lines'])} lines. {z['need']} of {z['space']} blank rows used. Min ink gap {min(detail['row_gaps']):.2f}."
  elif k in plans:
   z=plans[k][sn];reason=z['reason'];assert prev==reason
   if reason=='geometry':
    d,p,u=read_lines(k,source);test(k,source,z,d,p,sn)
    state='spacing';note=row['check']
   elif reason=='joined':
    assert z['junctions']
    note='One or more black letter shapes cross lines. No certified break.'
   elif reason=='touching dot':note='Check dot on in below top. Cannot move the p alone.'
   elif reason=='edge':note='Edge is bevel. Unresolved antialiasing at x509 and x805.'
   else:raise ValueError((k,reason))
  else:
   inkcheck(k,im,old[k][sn],f)
   data=study(k,n)
   if k=='l019':assert prev=='missing separator';note='Four visible plus signs. Missing between slots four and five.'
   else:
    assert prev=='geometry';state='ribbon study'
    note='Two-line reward zone needs a wider center. Recheck both ends in final art.'
   reason=prev
  if k in ['w056','w021','w017','w087']:note+=' Inspect letter against lower gold rule on the complete face.'
  totals[sn,state]+=1
  for role,h in measures(k,im):
   aspects.append(f'{role} {h*25.4/300:.3f} to {h*25.4/300*f:.3f}')
  allrows.append([k,row['name'],n,prev,state,reason,note,' | '.join(aspects),cards[k]['source_sha256'],cards[k]['print_sha256']])
 assert len(allrows)==240
 for n in ('15','20'):
  assert [totals[n,t] for t in ['spacing','ribbon study','held']]==[74,29,17]
  print(n,'geometric envelopes',totals[n,'spacing'],'Words and',totals[n,'ribbon study'],'conditional Lots')
 with open('ledger.csv','w') as f:
  wr=csv.writer(f);wr.writerow(['id','label','gain','prior','study_status','condition','check','sample_mm','source_sha256','print_sha256']);wr.writerows(allrows)
 print('Held at both sizes',[(row[0],row[1],row[5]) for row in allrows if row[4]=='held' and row[2]==15])
 assert {r[0] for r in allrows if r[4]=='held' and r[2]==15}=={r[0] for r in allrows if r[4]=='held' and r[2]==20}
 return allrows
if __name__=='__main__':report()
