from pathlib import Path
import sys
home=Path(__file__).resolve().parent
prior=home.with_name('native-fit')
sys.dont_write_bytecode=True
sys.path.insert(0,str(prior))
from refine import *
plans=json.loads((prior/'revised.json').read_text())
checked=list(csv.DictReader((prior/'results.csv').open()))
assert len(checked)==240 and len(plans)==90
for r in checked:
 if r['card'] in plans:assert plans[r['card']][r['gain_percent']]['reason']==r['current_screen']
def exceptions():
 return [k for k,p in plans.items() if p['20']['reason']!='geometry' or k=='w015']
def detail():
 marks=[]
 bands=Image.new('RGB',(1896,13*150),'white')
 for i,k in enumerate(exceptions()):
  im=get(k,True)
  x=i//13*948;y=i%13*150
  ImageDraw.Draw(bands).text((x+10,y),k+' '+cards[k]['label'], fill='#143243')
  bands.paste(im.crop((54,648,987,781)),(x+5,y+15))
  d,pts,u=read_lines(k,im)
  coords=d['cross']
  if k=='w052':coords=[[248,690,273,724]]
  if k=='w054':coords=[[796,697,819,739],[71,775,73,777]]
  if k=='w015':coords=json.load(open(prior/'scan.json'))[k][1][3][0] or [[320,692,344,734]]
  for l,t,r,b in coords:
   marks.append((k,l,t,r,b))
 bands.save('bands.png')
 at=Image.new('RGB',(5*348,267*math.ceil(len(marks)/5)),'#f8f3ed')
 for i,(k,l,t,r,b) in enumerate(marks):
  X=i%5*348;Y=i//5*267
  ImageDraw.Draw(at).text((X+10,Y+3),f'{k}   {l}  {t}    {r}  {b}',fill='black')
  cx,cy=(l+r)//2,(t+b)//2
  crop=get(k,True).crop((cx-42,cy-30,cx+42,cy+30))
  at.paste(crop.resize((336,240),Image.Resampling.NEAREST),(X+6,Y+24))
 at.save('joints.png')
 print(len(marks),'junctions',len(exceptions()),'Word bands')
def lot_atlas():
 for s in range(3):
  view=Image.new('RGB',(1712,5*352),'#f9f4ef')
  for i in range(10):
   k=f'l{s*10+i+1:03}'
   im=get(k,True)
   atx=i//5*856;aty=i%5*352
   y0={'l001':786,'l015':786,'l016':750,'l026':698,'l030':704}.get(k,713)
   if k in groupBoxes:y0=to_y(min(b[3] for b in groupBoxes[k]))-275
   view.paste(im.crop((94,y0,936,y0+318)),(atx+8,aty+26))
   ImageDraw.Draw(view).text((atx+7,aty+7),k+' '+cards[k]['label'],fill='black')
  view.save(f'lots{s}.png')
if __name__=='__main__':detail();lot_atlas()
