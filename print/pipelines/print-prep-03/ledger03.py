"""Cross-card checks from the saved 300 ppi files, including the ten old exceptions."""
from edition import *
from register03 import tracks
def certify():
 source=D/'run01'; idx=read(source/'index.json')
 control=read(source/'checks/w003.json')['geometry']['rail_id']
 old=H/'print-prep-02';archive=read(old/'run01/index.json')
 prev=[k for k in W if read(old/'run01/checks'/(k+'.json')).get('geometry',{}).get('fixed')]
 ok(set(prev)==set(['w006','w010','w057','w008','w014','w020','w023','w025','w028','w088']))
 audit=[];spacing=[]
 for k in W:
  z=read(source/'checks'/(k+'.json'));g=z['geometry']
  native=rgb(source/'native'/(k+'.png'));trim=rgb(source/'trim'/(k+'.png'))
  out=rail_id(native,trim)
  ok(control==g['rail_id']==out and not g['fixed']and not g['split'])
  ok(idx[k]['image']!=archive[k]['image'] and z['approved'] is False)
  ns=[row for row in z['spacing'] if row[0]=='paper']
  for unit,label,a,b in z['spacing']:
   ok(a>=b);spacing.append([k,unit,label,a,b,a-b])
  ref=[len(z['card'][name].split(' • '))for name in ['OT_REFS','NT_REFS']]
  audit.append([k,idx[k]['label'],1+W.index(k)//8,'study'if k in K else 'spanning verse'if k in prev else 'columns',*[(a+b)//2 for a,_,b,_ in map(c.trimbox,tracks())][:1],c.trimbox(tracks()[2])[0]+1,c.trimbox(tracks()[5])[1]+1,
   len(z['ability'])-1,*[len(p['rows']) for p in g['lines']],*ref,len(z['card']['TRIVIA_BULLETS']),min(g['gaps']),len(z['checks']),len(ns),min(a-b for u,l,a,b in ns),idx[k]['image']])
 for k in L+['w000','l000']:
  ok(idx[k]['image']==archive[k]['image'] and idx[k]['pixels']==archive[k]['pixels'],k,'preserved')
 for name,header,data in [('divider-review','id,name,sheet,proof02,spine px,step px,cross px,ability rows,OT rows,NT rows,OT refs,NT refs,facts,minimum play air native,contrast checks,trim gap checks,minimum trim gap surplus,trim SHA-256',audit),('spacing','id,scale,comparison,proof pixels,floor pixels,surplus',spacing)]:
  with (D/(name+'.csv')).open('w',newline='')as f:
   w=csv.writer(f);w.writerow(header.split(','));w.writerows(data)
 write(D/'plate-checks.json',dict(cards=len(audit),former=prev,samples=K,frame=CONTOUR,rails=tracks(),trim=list(map(c.trimbox,tracks())),protected=control,counts=len(spacing),candidates=30,backs=2,hold=True))
 print(len(audit),'Words',len(spacing),'gap checks',len(prev),'former exceptions',len(K),'samples',len(L),'original Lots')
if __name__=='__main__':certify()
