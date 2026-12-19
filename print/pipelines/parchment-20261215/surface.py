"""Use the same cut corners, gold plates and feathered stock as the four studies."""
from layout import *
from itertools import combinations
import traceback
def placement(k):
 im,z,T,roles,m=arrangement(k)
 grouped=[]
 for a,r in roles:
  if grouped and r['group']>=4 and r['role'][:2] in ['OT','NT'] and grouped[-1]['role'].startswith(r['role'][:2]) and r['dst'][3]==grouped[-1]['dst'][3]:
   prev=grouped[-1]
   assert r['src'][0]>prev['src'][2]and abs(r['src'][1]-prev['src'][1])<6
   assert r['dst'][0]-prev['dst'][2]>=9
   grouped[-1]=dict(prev,src=closed([prev['src'],r['src']]),dst=closed([prev['dst'],r['dst']]),role=prev['role']+'+'+r['role'])
  else:grouped.append(r)
 fail,log=reg.proof_air(k,m,grouped)
 extra=[]
 for unit,fn,lim in [('native',list,4),('paper',c.trimbox,2)]:
  B=[fn(r['dst']) for a,r in roles]+[fn(a)for a in m['boxes']]
  A=[fn(a) for a in m['boxes']]
  def test(t,d,l):
   log.append([unit,t,d,l])
   if d<l:extra.append([unit,t,d,l])
  test('all',min(v.gaps(a,b) for a,b in combinations(B,2)),lim)
  test('words',min(A[y][0]-A[x][2]for ls in m['ability']for x,y in pairwise(ls)),8 if unit=='native'else 5)
  test('lines',min(fn(y)[1]-fn(x)[3] for x,y in pairwise(m['marks'])),6 if unit=='native'else 4)
  test('left',fn((m['axis']-9,650,960,1220))[0]-max(p[2]for p in A),lim)
  test('right',min(fn(r['dst'])[0]for a,r in roles)-fn((0,0,m['axis']+9,1230))[2],lim)
 assert not fail+extra,(k,fail+extra)
 m['spacing']=log
 return im,z,T,roles,m
def test(k):
 try:placement(k);return k,None
 except Exception as e:return k,traceback.format_exc().splitlines()[-3:]
@cache
def rail():
 stock=h.stock();gold=h.framed()
 return stock,gold
def plate(k,im,m):
 stock,gold=rail()
 axis=m['axis'];bar=m['bar']
 out=im.copy()
 out.paste(stock,h.zone)
 # Remove stray wrap ink at the reference/trivia seam, leaving all three facts intact.
 for i in (0,1):
  for a in q.bands(k,im,i)[0]:
   l,t,r,y=a['bb']
   if y>1233:out.paste(stock.crop((l-52,345,r-52,345+y-1233)),(l,1233,r,y))
 for region in [(52,635,981,647),(52,647,81,1233),(960,647,981,1233)]:
  out.paste(gold.crop(region),region)
 # Extend unbroken frame segments over the unused reference joints.
 if axis!=497:
  out.paste(gold.crop((352,635,396,647)),(476,635))
 out.paste(gold.crop((960,762,981,807)),(960,905))
 # The shaft is continuous through the entire panel. The crossbar only ever touches its right side.
 out.paste(gold.crop((478,641,517,878)),(axis-19,641))
 piece=gold.crop((478,677,517,872))
 out.paste(piece.resize((39,1233-878),Image.Resampling.LANCZOS),(axis-19,878))
 track=gold.crop((496,911,981,943))
 out.paste(track.resize((981-axis+1,32),Image.Resampling.LANCZOS),(axis-1,bar-16))
 if k=='w008':
  reg.bottom_clearance(k,im,out,0)
  for a,b in [(43,86),(953,993)]:out.paste(im.crop((a,1391,b,1429)),(a,1391))
 d=ImageDraw.Draw(out)
 c.wing(d,(LEFT+axis-22)//2,m['head'],LEFT+5,axis-30,103)
 for y in m['splits']:c.split(d,LEFT+17,axis-43,y)
 c.split(d,axis+46,RIGHT-21,m['mid'])
 for x,lo,hi in [(m['dash'],m['notes'],m['script']-5),(m['sub'],m['trans']-2,1216)]:
  d.line((x,lo,x,hi),'#ab7842')
  d.line((x+1,lo,x+1,hi),'#f4d699')
 return out
if __name__=='__main__':
 with ProcessPoolExecutor(max_workers=5)as pool:data=dict(pool.map(test,[k for k in keys if k not in refs]))
 issues={k:t for k,t in data.items()if t}
 print('held',len(issues));print(*[(k,t[-1][:135])for k,t in issues.items()][:24],sep='\n')
 for k in list(issues)[:1]+['w090','w006']:
  im,z,T,art,m=arrangement(k)
  print(k,[(r['role'],r['dst'])for a,r in art if r['group']>=4])
