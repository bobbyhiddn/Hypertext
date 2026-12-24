"""Check the small difference at high resolution, in a crop only."""
from proof import *
import subprocess
plan=json.loads(Path('checks/plan.json').read_text())
data=[]
for pg,keys in enumerate(pages,1):
 for row,k in enumerate(keys):
  if k[0]!='w':continue
  for idx,pct in enumerate(['15','20'],1):
   rect=plan[k][pct]
   x=(100+800*idx+164)*4;y=round((136+314*row)*1200/72)+4*439
   cmd=['pdftoppm','-singlefile','-r','1200','-f',str(pg),'-l',str(pg),'-x',str(x),'-y',str(y),'-W','2060','-H',str((rect['bounds'][1]-444)*4),'-gray',DOC]
   im=Image.open(io.BytesIO(subprocess.check_output(cmd)))
   cc=components(im,0,0,im.width,im.height,124)
   hist=Counter(b-a for l,a,r,b,m in cc if 8<=r-l<=88 and 29<=b-a<=100 and m>=104 and l>0 and r<im.width)
   mode=max(range(34,70),key=lambda n:hist[n-1]+hist[n]+hist[n+1])
   vals=[a for a,n in hist.items() if abs(a-mode)<=2 for _ in range(n)]
   measured=median(vals)/4
   print(k,pct,rect['target'],measured,len(vals))
   assert len(vals)>15 and abs(measured-rect['target'])<.55
   data.append([k,pct,rect['target'],measured,len(vals)])
Path('checks/at-1200dpi.json').write_text(json.dumps(data,indent=1))
