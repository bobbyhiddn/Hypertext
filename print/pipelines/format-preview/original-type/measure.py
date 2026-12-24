"""Checks every transformation against the same hashed print used as the original."""
from lotstudy import *
import csv
def sample(im,b,light=False,low=7,high=28):
 c=im.crop(b).convert('L')
 if light:c=ImageOps.invert(c)
 vals=[]
 for z in components(c,122 if light else 112):
  x,y,r,s=bb(z)
  if 3<=r-x<=42 and low<=s-y<=high and len(z)>=10:vals.append(s-y)
 if not vals:raise ValueError(b)
 return median(vals)
def measures(k,im):
 if k[0]=='w':return [('x-height',stats[k]['height'])]
 # The two reward lines and each printed composition caption are measured separately.
 vals=[('chapter',sample(im,[129,218,625,273],True,16,35)),('portion',sample(im,[129,275,625,320],True,16,35))]
 if k in groupBoxes:
  return vals+[(r['caption'],sample(im,b,False,11)) for r,b in zip(lots[k]['recipe']['groups'],groupBoxes[k],strict=True)]
 n=lots[k]['cards']
 centers={5:[156,264,379,494,602],6:[156,251,337,417,506,601],7:[150,225,300,375,450,525,601]}[n]
 for i,role in enumerate(lots[k]['recipe'].get('composition',['NOUN','VERB','ADJECTIVE','NAME','TITLE'])):
  x=centers[i];w=30 if role!='ADJECTIVE' else {5:46,6:39,7:33}[n]
  vals.append((role,sample(im,[x-w,565,x+w,594],False,9)))
 if k=='l027':vals.append(('PAIR',sample(im,[512,635,633,658],False,13)))
 return vals
def inkcheck(k,im,z,f):
 # Count pixels in the source passages. Every dark stroke must be covered once.
 if k[0]=='w':
  d=2 if k=='w076' else 0
  boxes=[([83,469-d//2,677,525-d],False)]
  src=z['body']
  assert z['area'][0] <= src[0][5]
  assert src[-1][5]+src[-1][7] <= z['area'][1]+.01
  for a,b in z['cuts']:
   x,r=(79,677) if 550<a<710 else (61,696)
   assert im.crop((x,a,r,b)).convert('L').getextrema()[0]>=137
  if not z['reason']:
   for i,q in enumerate(src):
    assert 84-1e-6<=q[4] and q[4]+q[6]<=676.001
    if i and q[1]==src[i-1][1]:
     r=src[i-1]
     assert q[0]>r[2] and im.crop([r[2],q[1],q[0],q[3]]).convert('L').getextrema()[0]>=116
 else:
  boxes=[([127,218,627,273],True),([127,275,627,320],True)]
  boxes+=[(q,False) for q in groupBoxes[k]] if k in groupBoxes else [([99,510,659,657 if k=='l027' else 622],False)]
  src=z['body']
 for b,light in boxes:
  c=im.crop(b).convert('L')
  bw=c.point(lambda v:255*int(v>130 if light else v<105))
  mask=Image.new('L',c.size)
  for x,y,r,s,*_ in src:
   zone=Image.new('L',c.size)
   ImageDraw.Draw(zone).rectangle((x-b[0],y-b[1],r-1-b[0],s-1-b[1]),fill=1)
   mask=ImageChops.add(mask,zone)
  missed=ImageChops.multiply(bw,mask.point(lambda v:255*(v!=1)))
  if missed.getbbox():raise ValueError(('coverage',b,missed.getbbox(),missed.histogram()[255]))
 for x,y,r,s,X,Y,W,H in z['op']:
  assert 0<=x<r<=750 and 0<=y<s<=1050 and 0<=X<X+W<=750 and 0<=Y<Y+H<=1050
 for i,q in enumerate(src):
  x,y,r,s,X,Y,W,H=q
  assert abs(W/(r-x)-f)<1e-8 and abs(H/(s-y)-f)<1e-8
  for t in src[:i]:
   assert X>=t[4]+t[6] or X+W<=t[4] or Y>=t[5]+t[7] or Y+H<=t[5],(k,q,t)
def build():
 fplan={};summary=Counter();failed=[];rows=[]
 for k in cards:
  im=get(k);get(k,True);data={};fplan[k]=data
  try:
   ms=measures(k,im)
   for n in (15,20):
    f=1+n/100
    p=(word if k[0]=='w' else lot)(k,im,f)
    inkcheck(k,im,p,f)
    summary[(n,k[0],p['reason'])]+=1
    p['measures']=ms
    data[str(n)]=p
    for i,(role,m) in enumerate(ms):
     rows.append([k,cards[k]['label'],n,p['reason'] or 'clear',i+1,role,m,round(m*f,3),round(m*25.4/300,3),round(m*f*25.4/300,3),p['lines'],p['extra'],p['need'],round(p['space'],2)])
  except Exception as err: failed.append((k,n if data else '-',str(err)))
 print('issues',len(failed),failed[:25]);print(summary)
 if failed:raise ValueError('Stop. Check incomplete measurements.')
 assert len(fplan)==120
 (out/'plan.json').write_text(json.dumps(fplan,indent=1,ensure_ascii=False))
 with (out/'fit.csv').open('w') as f:
  w=csv.writer(f);w.writerow('card name percent result ordinal role source_px target_px source_mm target_mm rows reclaimed_px reflow_needs_px budget_or_ribbon_gap_px'.split());w.writerows(rows)
 print('height measurements',len(rows))
if __name__=='__main__':build()
