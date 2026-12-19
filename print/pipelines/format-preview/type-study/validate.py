"""Audit the two size trials and render the comparison sheets at their physical dimensions."""
from layout import *
from proof import pages, DOC
from PIL import ImageChops
import subprocess,io,sys,re,csv
p=Path('checks')
def check_deck():
 z=json.loads((p/'plan.json').read_text())
 assert set(z)==set(cards)==set(ref) and len(z)==120
 published=json.loads(Path('site/trials.js').read_text().split(', trials=',1)[1].strip()[:-1])
 assert set(published)==set(z)
 report=[];tight=[]; counts=Counter()
 for k,test in z.items():
  im=trim(k);m=metrics[k];is_word=k[0]=='w'
  if is_word:
   assert m['h']==word_gauge(im)[0]
   recipe=json.loads((repo/cards[k]['source']).parents[1].joinpath('card.json').read_text())['content']
   assert ref[k]['body']==recipe['ABILITY_TEXT']
   assert ref[k]['stats']==[int(recipe['STAT_'+v]) for v in ['LORE','CONTEXT','COMPLEXITY']]
   assert ref[k]['cost']==dict(COMMON=0,UNCOMMON=0,RARE=1,GLORIOUS=2)[recipe['RARITY_TEXT']]
  else:
   assert lot_gauge(im,k)==m['labels']
   counts['lot_slots']+=lots[k]['cards']
  for i,(pct,r) in enumerate(test.items(),1):
   f=1+int(pct)/100
   assert published[k][i]==[r['op'],r['lines']]
   tt=[v for v in r['op'] if v[0]=='t']
   for op in r['op']:
    if op[0]=='t':box=edges(op)
    elif op[0]=='r':
     _,x,y,w,h,col=op;box=(x,y,x+w,y+h)
    else:
     _,x,y,w,h,u,v=op;box=(u,v,u+w,v+h)
     if op[0]=='i':
      assert w==634 and v>=538 and x==62 and u==62
      assert y+h<=1050 and x+w<=750
     else:assert op[0]=='s' and y+h<=1740 and x+w<=1200
    l,t,ri,b=box
    assert 57<=l<ri<=700 and ((434<=t<b<=991) if is_word else (201<=t<b<750)),(k,op,box)
   for j,v in enumerate(tt):
    a,b,c,d=edges(v)
    for u in tt[:j]:
     x,y,right,bottom=edges(u)
     assert max(x-c,a-right,y-d,b-bottom)>2.45,(k,pct,u,v)
   if is_word:
    assert tt[0][1]=='ABILITY' and ' '.join(t[1] for t in tt[1:])==recipe['ABILITY_TEXT']
    assert all(abs(v[4]*X/m['h']-f)<0.00001 for v in tt[1:])
    assert sum(b-a for a,b in r['cuts'])==r['extra'] and r['clear']>=2.8
    assert not any(a<538 or b>990 for a,b in r['cuts'])
    for a,b in r['cuts']:
     if not ((616<=a<b<=625) or (705<=a<b<=714)):
      assert im.crop((82,a,672,b)).convert('L').getextrema()[0]>=112,(k,a,b)
    counts['words_'+pct]+=1;counts['words_extra_'+pct]+=int(bool(r['extra']))
    counts['words_4_lines_'+pct]+=int(r['lines']==4)
    if r['extra']>=17 and pct=='20':tight.append(k)
   else:
    a,b,c=ref[k]['stats']
    assert [x[1] for x in tt[:2]]==[f'CHAPTER VALUE: {a} POINTS',f'PORTION VALUE: {b}/{c} LETTERS']
    assert all(abs(v[4]*CAP/h-f)<.00001 for v,h in zip(tt[:2],band_caps(im),strict=True))
    labels=[t for t in tt[2:] if t[1]!='+']
    assert [t[1] for t in labels]==[v[0] for v in m['labels']]
    assert all(abs(v[4]*CAP/r0[1]-f)<.00001 for v,r0 in zip(labels,m['labels'],strict=True))
    if len(labels)>2:
     assert sum(t[1]=='+' for t in tt)==len(labels)-1
     assert sum(o[0]=='s' for o in r['op'])==2*len(labels)-(1 if k=='l027' else 0)
    counts['lots_'+pct]+=1
   report.append([k,ref[k]['title'],pct,'x' if is_word else 'caps',str(r['base']),str(r['target']),str(r.get('ribbon','')),r['lines'],r.get('step',''),r.get('clear',''),r.get('extra',''),str(r.get('cuts',[]))])
 with (p/'fit.csv').open('w',newline='') as out:
  w=csv.writer(out)
  w.writerow('id name increase_percent metric original_px target_px original_ribbon_px lines line_pitch_px minimum_gap_px added_rows removed_rows'.split())
  w.writerows(report)
 print(counts,'tightest',tight)
 assert counts['lot_slots']==170
 return counts
def check_paper():
 from PIL import ImageDraw
 cases=[]
 for name,pp in [(DOC,pages),('checks/Mighty-Scatter.pdf',pages[:1])]:
  info=subprocess.check_output(['pdfinfo',name],text=True)
  assert '612 x 792 pts' in info and int(re.search(r'Pages:\s+(\d+)',info)[1])==len(pp)
  for idx,names in enumerate(pp,1):
   # Render at 300 dpi. Half-away pixel rounding is allowed at the 136pt and 450pt rows.
   r=subprocess.run(['pdftoppm','-singlefile','-r','300','-f',str(idx),'-l',str(idx),'-png',name],capture_output=True,check=True)
   assert not r.stderr,r.stderr
   im=Image.open(io.BytesIO(r.stdout)).convert('RGB')
   assert im.size==(2550,3300)
   y=round(755*300/72)
   ruler=im.crop((0,y-3,795,y+3)).convert('L').point(lambda n:255 if n<145 else 0).getbbox()
   assert ruler and abs(ruler[0]-100)<=3 and abs(ruler[2]-700)<=3,ruler
   for j,key in enumerate(names):
    y=round((136+j*314)*300/72)
    for col,ratio in enumerate([1,1.15,1.20]):
     x=100+800*col
     box=im.crop((x-8,y-8,x+758,y+1058))
     mask=box.convert('L').point(lambda n:255 if n<146 else 0)
     a,b,u,v=mask.getbbox()
     assert abs(u-a-750)<=2 and abs(v-b-1050)<=2,(key,col,(a,b,u,v))
     if key[0]=='w':
      # Measure the actual rasterized lowercase body, excluding heading and frame.
      card=im.crop((x,y,x+750,y+1050))
      if not col:h=word_gauge(card)[0]
      else:
       plan=json.loads((p/'plan.json').read_text())[key][str(15 if col==1 else 20)]
       ys=plan['bounds'][1]
       target=plan['target']
       cc=components(card,162,439,682,ys-4,121)
       vals=[vv-yy for xx,yy,uu,vv,n in cc if abs(vv-yy-target)<=1.6 and 3<=uu-xx<=21 and n>=11]
       assert len(vals)>=12
       h=median(vals)
      assert abs(h-metrics[key]['h']*ratio)<=1,(key,col,h)
      cases.append([key,ratio,h])
   im.thumbnail((800,1036));im.save(p/('page'+str(idx)+('.png' if name==DOC else '-short.png')))
 print('PDFs passed. 30 measured card rectangles at 750 x 1050, 5 scale lines at 600 px, 300 dpi.')
 print('Rasterized sample heights',cases)
 return cases
if __name__=='__main__':
 counts=check_deck()
 h=check_paper()
 (p/'validation.json').write_text(json.dumps(dict(counts=counts,word_raster_samples=h,failures=[]),indent=1))
