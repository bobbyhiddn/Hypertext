import pack as b
import verify01 as v
import subprocess as sp
D=b.D;ix=b.HOME
def compare_guide():
 data=b.read(ix/'index.json')
 assert b.file_sha(b.GUIDE)==b.file_sha(b.KIT/'Print-at-home'/b.GUIDE.name)
 with (b.GUIDE.parent/'abilities.csv').open() as f:links=list(b.csv.DictReader(f))
 assert len(links)==19
 for row in links:
  k='w%03d'%int(row['Number'])
  assert data[k]['label']==row['Name'] and data[k]['ability']==row['Printed ability']
 cuts=b.read(b.GUIDE.parent/'cuts.json')
 assert len(cuts)==11
 for q in cuts:
  k=q['card'];x,y,r,t=q['crop']
  native=b.rgb((D/'build01'/'native' if k in b.W else b.SRC/'native')/(k+'.png'))
  assert b.sha(native.crop(q['crop']).tobytes())==q['guide']
  rect=(68+round(x*689/1024),45+round(y*1034/1536),68+round(r*689/1024),45+round(t*1034/1536))
  l,u,h,d=rect
  moves={dy for left,right,a,c,dy in b.moves[k]['records'] if max(l,left)<min(h,right) and max(u,a)<min(c,d)}
  assert len(moves)==1,(k,rect,moves)
  dy=moves.pop()
  upload=b.rgb(b.KIT/b.path(k))
  original=b.rgb(b.SRC/'frame'/(k+'.png'))
  assert upload.crop((l,u+dy,h,d+dy)).tobytes()==original.crop(rect).tobytes(),k
 print('Guide matched 19 ability texts and 11 illustration crops to the final faces')
def run():
 compare_guide()
 out=ix/'duplex'
 if not out.exists():v.booklet(ix,out)
 a=v.verify(ix,out)
 assert a['deck']['placement_count']==240
 b.dump(ix/'verified.json',a)
 print('Home PDF',out/v.PROOF)
if __name__=='__main__':run()
