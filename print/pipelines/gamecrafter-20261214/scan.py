from placement import *
def scan(task):
 folder,k,info=task
 orig=(D/'build01' if k[0]=='w' and k!='w000' else P/'frame')/(k+'.png')
 a=Image.open(orig); b=Image.open(folder/(k+'.png'))
 assert a.size==b.size==(825,1125) and b.mode==a.mode=='RGB'
 assert sha(b.tobytes())==info['pixels'] and sha(a.tobytes())==info['source']
 if k.endswith('000'):
  assert a.tobytes()==b.tobytes()
  return []
 p=[]
 for l,r,u,v,dy in info['records']:
  # The series lettering is translated separately on the bottom navy strip.
  if info['footer']: v=min(v,info['footer'][0]-info['footer'][2])
  if u>=v:continue
  assert a.crop((l,u,r,v)).tobytes()==b.crop((l,u+dy,r,v+dy)).tobytes(),(k,u,v,dy)
 for l,r,u,v in info['cuts']:
  # Borders continue through these unlettered rows.
  ch=a.crop((max(100,l),u,min(729,r),v)).getchannel('R')
  if ch.getextrema()[0]<108:p.append([u,v,ch.getextrema()[0]])
 if info['footer']:
  u,v,t=info['footer'];y=u-t-info['base']
  assert a.crop((102,u,351,v)).tobytes()==b.crop((102,y,351,y+v-u)).tobytes()
  m=b.crop((105,1050,332,1061)).getchannel('R')
  if m.getextrema()[1]>90:p.append(['lower',m.getextrema()[1]])
  # Find the actual runs that cross the centre of the number, type, gem
  # and rarity. Separate these from the outside metal edge of each badge.
  from labels import detect
  spans=detect(folder/(k+'.png'))
  for j,regions in enumerate(spans):
   core=[(start,end)for start,end in regions if start<=95 and end>=90]
   if len(core)!=1 or core[0][0]<75 or core[0][1]>107:p.append(('label',j,regions))
  assert 0<=t<=8 and y>=1028
  assert b.crop((0,472,825,1007)).tobytes()==a.crop((0,472,825,1007)).tobytes()
 else: assert info['records'][0][2]+info['shift']==76 and info['records'][-1][3]+info['records'][-1][4]==1049
 return p
def check(folder):
 z=read(folder/'position.json')
 with ProcessPoolExecutor(max_workers=5) as pool:
  problems={k:m for k,m in zip(z,pool.map(scan,[(folder,k,v)for k,v in z.items()]))if m}
 print(len(z),'records',len(problems),'flags',list(problems.items())[:8])
 print(Counter(str(i[0])for p in problems.values()for i in p))
 assert not problems,list(problems.items())[:4]
if __name__=='__main__':check(D/sys.argv[1])
