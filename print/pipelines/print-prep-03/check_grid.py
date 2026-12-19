from clearance import *
def trial(k):
 try:
  _,_,_,_,fields,g=position(k)
  ok((g['axis'],g['cross'],g['fixed'],g['split'])==(AXIS,CROSS,None,0),k)
  err,_=proof_air(k,g,[z for a,z in fields])
  if err:return k,'spacing',str(err[:2])
  return k,'placed',''
 except Exception as e:
  return k,type(e).__name__,str(e)[:145]
if __name__=='__main__':
 keys=['w020','w023','w014','w057','w008','w090','w003','w004','w015','w065']
 keys+=sorted((k for k in W if k not in keys),key=lambda k:-len(rows[k]['ability']))
 with ProcessPoolExecutor(max_workers=4) as p: r=list(p.map(trial,keys))
 assert len(set(k for k,_,_ in r))==90
 write(D/'grid-test.json',r)
 print(Counter(v for k,v,t in r));print([z for z in r if z[1]!='placed'][:40])
