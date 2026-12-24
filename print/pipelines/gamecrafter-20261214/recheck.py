"""Read-only review of the actual deliverables, including a simulated cut at the safe line."""
from pack import *
from seal import validate,name
from labels import detect
import zipfile,io,subprocess
def prove():
 validate()
 subprocess.run(['sha256sum','-c','--quiet','SHA256SUMS'],check=True,cwd=KIT)
 paper=read(HOME/'verified.json')
 book=HOME/'duplex/Hypertext-Parallel-Home.pdf'
 assert file_sha(book)==paper['pdf']
 assert paper['deck']['placement_count']==240 and paper['deck']['ruler_px']==600
 assert paper['guide']['guide']==file_sha(KIT/'Print-at-home'/GUIDE.name)
 with zipfile.ZipFile(name) as z:
  assert not z.testzip()
  expected={str(f.relative_to(D))for f in KIT.rglob('*')if f.is_file()}
  assert len(z.namelist())==len(expected)==128 and expected==set(z.namelist())
  for f in expected:assert z.read(f)==(D/f).read_bytes()
  labels=[];sides=[]
  for k in keys:
   fn=path(k)
   a=Image.open(io.BytesIO(z.read('Parallel-01/'+fn.as_posix())))
   b=rgb(HOME/'trim'/(k+'.png'))
   assert a.size==(825,1125) and a.mode=='RGB' and a.format=='PNG'
   assert b.size==(750,1050) and a.crop((37,37,787,1087)).tobytes()==b.tobytes()
   assert a.crop((75,75,750,1050)).tobytes()==b.crop((38,38,713,1013)).tobytes()
   if k.endswith('000'):
    assert a.tobytes()==rgb(SRC/'frame'/(k+'.png')).tobytes()
    continue
   if k in L:
    assert min(moves[k]['records'][0][2]+moves[k]['shift'],1125-(moves[k]['records'][-1][3]+moves[k]['records'][-1][4]))>=75
    continue
   g=read(D/'build01'/(k+'.json'))
   for x,y,r,t in g['ink_bounds']:
    u,v=68+x*689/1024,68+r*689/1024
    assert u>=75 and v<=750
    sides.append(min(u,825-v))
   crop=rgb(D/'build01'/(k+'.png'))
   assert a.crop((0,472,825,1007)).tobytes()==crop.crop((0,472,825,1007)).tobytes()
   assert all(v[2]>=v[3] for v in g['clearance'])
   lower=a.crop((105,1050,332,1061)).getchannel('R')
   assert lower.getextrema()[1]<=90
   labels.extend(min(i for i,j in row if i<=95 and j>=90)for row in detect(KIT/fn))
 print('ZIP and two PDF checks passed. All 122 cut images match the duplex tiles. Earliest detected top mark',min(labels),'minimum Word panel side margin',round(min(sides),1))
if __name__=='__main__':prove()
