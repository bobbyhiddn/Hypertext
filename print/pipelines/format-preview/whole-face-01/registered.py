"""Keep all header, art, label, pip and footer positions fixed. Placements only."""
from fixed import *
def plan(k,n,im):
 latest=new.get(k,{}).get(str(n))
 old=latest or plans[k][str(n)]
 if 'need' not in old:return dict(state='source',cause=old['reason'])
 z=copy.deepcopy(old)
 cap,take=space(k,im)
 used=z['need']
 normal=cap
 if cap<used:cap,take=space(k,im,False)
 if cap<used:return dict(state='short',need=used,normal=normal,max=cap)
 cuts,count=take(used)
 displacement=sum(b-a for tag,a,b,cols in z['cuts'] if b<=654)-sum(b-a for tag,a,b,cols in cuts if b<=654)
 z.update(cuts=cuts,paired=count,space=cap,area=[a+displacement for a in z['area']],heading_y=z['heading_y']+displacement)
 for item in z['dest']:item[-1]+=displacement
 if latest:
  z['baseline']=[b+displacement for b in z['baseline']]
  validate(k,n,z)
 else:
  d,p,u=read_lines(k,im)
  assert not d['cross'] and not d['edge']
  test(k,im,z,d,p,n)
  f=1+n/100
  assert z['area'][0]+2.999<=z['heading_y']
  assert z['heading_y']+height(z['hero'])*f+4.999<=min(a[-1] for a in z['dest'])
  assert max(a[-1]+(a[4]-a[2])*f for a in z['dest'])<=z['area'][1]-2.999
 return dict(state='tighter' if cap!=normal else 'standard',need=used,normal=normal,cap=cap,
  room=cap-used,area=z['area'],rows=len(z.get('lines',[])) or z.get('rows'),widths=z['widths'],reclaim=cuts,
  origin='contours/new.json' if latest else 'native-fit/revised.json',dy=displacement,body='intact')
def main():
 survey={}
 for k in plans:
  im=get(k,True)
  for n in (15,20):
   try:z=plan(k,n,im)
   except Exception:
    print(k,n);raise
   survey.setdefault(k,{})[str(n)]=z
 for n in ('15','20'):
  print(n,Counter(v[n]['state'] for v in survey.values()))
  print('under 3 spare rows',[(k,v[n]['room']) for k,v in survey.items() if v[n].get('room',10)<3])
  print('short',[(k,v[n]) for k,v in survey.items() if v[n]['state']=='short'])
 (parent/'fixed-pips.json').write_text(json.dumps(survey,indent=1))
if __name__=='__main__':main()

