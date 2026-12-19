from refine import *
from diagrams import diagram_plan
def report():
 rows=[];counter=Counter()
 words=json.loads((D/'revised.json').read_text());lplans=json.loads((D/'diagrams.json').read_text())
 for k in sorted(cards):
  info=cards[k]
  im=get(k,True);cm=get(k)
  if k in words: data,pts,_=read_lines(k,im)
  for n in ['15','20']:
   p=old[k][n]
   prior=p['reason'] or 'clear'
   f=1+int(n)/100
   if k in words:
    z=words[k][n];reason=z['reason'];note=''
    if reason=='geometry':
     assert not data['cross'] and not data['edge']
     test(k,im,z,data,pts,n)
     assert abs(sum(b-a for tag,a,b,_ in z['cuts'])-z.get('split_language',0)-z['need'])<.001
     note=f"{z['rows']} rows. Move {z['need']} of {z['space']} native rows of blank space."
    elif reason=='height':note=f"{z['short']} native rows short across {z['rows']} rows."
    elif reason=='joined':note="Connected across baselines. Keep unbroken."
    elif reason=='touching dot':note="Dot on the i in 'in' touches the p in 'top'. Keep together."
    elif reason=='edge':note="Frame speck and low-contrast connection. Recheck before separation."
   else:
    inkcheck(k,cm,p,f)
    if k in lplans:
     z=lplans[k][n];assert diagram_plan(k,int(n))==z
     reason=z['reason'];note=f"Two rows. Gap {z['space']} native pixels."
     if k=='l019':note+=' Missing plus between adjacent ADJECTIVE slots.'
    else:
     assert prior=='clear';reason='geometry';note='Original reward and diagram geometry rechecked.'
   counter[n,reason]+=1
   rows.append([k,info['label'],n,prior,reason,note])
 assert len(rows)==240
 with (D/'results.csv').open('w',newline='') as f:
  wr=csv.writer(f);wr.writerow(['card','name','gain_percent','first_pass','current_screen','check']);wr.writerows(rows)
 print(counter)
 for n in ['15','20']:
  print(n,'held',[(r[1],r[4]) for r in rows if r[2]==n and r[4]!='geometry'])
 print('Changed safety group',[(k,z['15']['reason']) for k,z in words.items() if z['15']['old']=='clear' and z['15']['reason']!='geometry'])
 print('Breakdown',Counter((r[3],r[4]) for r in rows if r[2]=='15'))
if __name__=='__main__':report()
