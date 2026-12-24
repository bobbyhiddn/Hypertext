"""Negative controls for spacing and symbols. Never edits source or proof files."""
from verify3 import validate,new,find
from scan_lots import marks,get
from copy import deepcopy
def expect(tag,k,n,change):
 z=deepcopy(new[k][str(n)])
 change(z)
 try:validate(k,n,z)
 except AssertionError:
  print('Rejected',tag)
  return
 raise ValueError('missed '+tag)
def mutate(z):
 for d in z['dest']:
  if not d[0]:d[6]+=.25
def clip(z):z['dest'][0][2]+=1
def up(z):
 for d in z['dest']:
  if d[0]==1:d[7]-=3.25
def cost(z):z['space']=z['need']-1
def cut(z):z['cuts'][0][1:]=[707,708,[[75,958]]]
if __name__=='__main__':
 expect('drifting center','w013',15,mutate)
 expect('clipped letter','w085',15,clip)
 expect('closed leading','w056',15,up)
 expect('over budget','w013',20,cost)
 expect('cut on ink','w015',15,cut)
 expect('dropped run','w013',15,lambda z:z['dest'].pop())
 for i in ('w003','w004','w054'):
  try:find(i,15)
  except AssertionError:print('Held',i)
  else:raise ValueError(i)
 assert 'w052' not in new # independent visual override
 for t in (110,125,140):
  a,b=[marks(get(k,True),k,t) for k in ['l019','l023']]
  assert len(a)==4 and len(b)==5 and not any(abs(x-637)<17 for x,*_ in a)
  assert sum(abs(x-637)<17 for x,*_ in b)==1
 print('Missing and present separator distinguished at three thresholds')
