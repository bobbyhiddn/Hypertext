from base import *
from audit import *
from learn import checkroles,check_ink
from collections import Counter
from copy import deepcopy
def reject(test):
 try:test()
 except (ValueError,AssertionError):return
 raise AssertionError('negative control succeeded')
allchecks=read(base/'verification.json')
d=base/'trial01'
stats=Counter()
for x in allchecks['checks']:
 k=x['tag'][:4];v=x['tag'][-1];g=int(x['tag'][5:7])
 z=read(d/(x['tag']+'.json'))
 im,orig,ref,c=load(k)
 n=Image.open(d/(x['tag']+'-native.png')).convert('RGB')
 t=Image.open(d/(x['tag']+'.png')).convert('RGB')
 require(not issues(z['audit']) and z['audit']==x['contrast'])
 require(all(h>=m for name,h,m in x['gaps']))
 stats['spacing checks']+=len(x['gaps']);stats['contrast pairs']+=2*len(x['contrast'])
 if c:
  # The language region, reference marks and trivia retain their source
  # geometry. The lowest stroke on two cards now lies off the gold rule.
  require(pixels(orig.crop((0,704,750,964)))==pixels(t.crop((0,704,750,964))))
  require(pixels(orig.crop((0,0,750,430)))==pixels(t.crop((0,0,750,430))))
  for f in z['fields']:
   if f['role'] in ['left-script','left-refs','right-script','right-refs','left-translit','right-translit']:
    a,b,r,q=trimbox(f['dst'])
    require(orig.crop((a-1,b-1,r+1,q+1)).tobytes()==t.crop((a-1,b-1,r+1,q+1)).tobytes())
    stats['fixed language and reference trims']+=1
  for col in ['left-refs','right-refs','left-script','right-script','ot-1','nt-2']:
   f=next(s for s in z['fields'] if s['role']==col)
   wrong=n.copy();wrong.paste('white',f['dst'])
   reject(lambda:checkroles(im,wrong,z['fields']));stats['blocked missing fields']+=1
  tt=selected[k]['facts']
  for bad in (tt[:2],tt+['extra'],tt[::-1],tt[1:]+tt[1:2]):
   reject(lambda:trivia.verify(tt,bad));stats['blocked trivia errors']+=1
  # F always exhausts the left column before beginning the right.
  if v=='F':
   a,b=z['flow'];require(a['bounds'][2]<b['bounds'][0])
   ordered=' '.join(a['lines']+b['lines'])
   require(ordered=='ABILITY '+c['ABILITY_TEXT']);stats['column orders']+=1
 else:
  require(pixels(orig.crop((0,0,750,181)))==pixels(t.crop((0,0,750,181))))
  for l,b in [(553,652),(754,820),(1090,1451)]:
   area=(75,l,951,b)
   require(pixels(n.crop(area))==pixels(im.crop(area)));stats['fixed Lot regions']+=1
  for f in z['fields']:
   if f['role'].startswith('plus-'):
    q=t.crop(trimbox(f['dst']))
    require(sum(q.getchannel('R').histogram()[:135])>=8);stats['printed pluses']+=1
require(len(allchecks['checks'])==24 and len(allchecks['pdf'])==2)
print(dict(stats))
write(base/'checks/regression.json',dict(stats))
