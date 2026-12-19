from proof import *
from PIL import ImageStat
from panels import A,B
import subprocess,re,itertools,collections
def actual(p,pn):
 return I.open(BytesIO(subprocess.check_output(['pdftoppm','-f',str(pn),'-l',str(pn),'-singlefile','-r','300',str(p)]))).convert('RGB')
def diff(u,v):
 return round(ImageStat.Stat(ImageChops.difference(u.resize((275,475),lan),v.resize((275,475),lan))).mean[0],3)
def run():
 layout=json.loads((C/'layout.json').read_text())
 assert not layout['errors'] and len(layout['sizes'])==14
 gap=min(min(x,y,825-r,1425-b) for x,y,r,b in [r['box'] for r in layout['text']])
 assert gap>=46
 assert all(sha(Path(q['file']))==q['sha256'] for q in layout['art'].values())
 for fn,cnt in [(read,16),(fold,4)]:
  out=subprocess.check_output(['pdfimages','-list',fn],text=True).splitlines()[2:]
  # Independent native-resolution JPEG check avoids the renderer rounding 37.5 bleed pixels.
  prefix=str(C/('proof' if cnt==4 else 'read'))
  subprocess.run(['pdfimages','-j',fn,prefix],check=True)
  for nr in range(cnt):
   i,j=divmod(nr,2 if cnt==4 else 8)
   back=(j if cnt==4 else j//4)
   side=['Face','Back'][back]
   art=upright(str(i+1)+'-'+['Learn','Table'][i]+'-'+side+'.png',back)
   if cnt==16:
    a=38+(j%4)*825
    art=art.crop((a,38,a+825,1463))
   blob=BytesIO();art.save(blob,'JPEG',quality=96 if cnt==4 else 94,subsampling=0,optimize=True)
   assert Path(prefix+'-%03d.jpg'%nr).read_bytes()==blob.getvalue(),(fn,nr)
  assert len(out)==cnt and all(t.split()[12:14]==['300','300'] for t in out)
 results=[]
 for i,n in enumerate(['Learn','Table']):
  for j,s in enumerate(['Face','Back']):
   name=f'{i+1}-{n}-{s}.png'
   design=upright(name,j);p=actual(fold,2*i+j+1)
   assert p.size==(4200,2550)
   for k in range(4):
    x=38+k*825;tx=450+k*825
    plan=design.crop((x,38,x+825,1463))
    folded=p.crop((tx,563,tx+825,1988))
    reader=actual(read,i*8+4*j+k+1)
    assert reader.size==plan.size
    a,b,w=min(diff(plan,p.crop((tx+dx,yy,tx+dx+825,yy+1425))) for yy in [562,563] for dx in (0,1)),diff(plan,reader),diff(plan,folded.transpose(T.ROTATE_180))
    assert max(a,b)<10 and 2*max(a,b)<w,(name,k,a,b,w)
    results.append((name,k+1+4*j,a,b))
 assert [(int((4200-(450+825*k+412)-450)//825)+5) for k in range(4)]==[8,7,6,5]
 L=[(2,7),(8,1)];Rr=[(3,6),(5,4)];stack=[(b,a) for a,b in reversed(L)]+Rr
 assert stack==[(1,8),(7,2),(3,6),(5,4)] and A[3][1]=='Play your hand' and B[3][1]=='Score once'
 print('Print/reader checks',len(results),max(t[2] for t in results),max(t[3] for t in results),'clearance',gap)
 return dict(panels=results,clearance=gap,stack=stack,body_pt=sorted(set(round(q[2]*.24,2) for q in layout['sizes'])))
def situations():
 # These four 5-card Lots exercise four legal deals. Check every subset and single TITLE swap.
 Cnt=collections.Counter
 roles={'Pentateuch':'NVAST','Psalm':'AAAVN','Oracle':'VVVSA','Parable':'NNNVA'}
 rule=(R/'docs/rules.md').read_text()
 for note in ['Pentateuch (NOUN + VERB + ADJ + NAME + TITLE)','Psalm (ADJ ×3 + VERB + NOUN)','Oracle (VERB ×3 + NAME + ADJ)','Parable (NOUN ×3 + VERB + ADJ)','Redeem is disabled in two-player games','A player may earn both']:
  assert note in rule,note
 def match(hand,lot):
  h=Cnt(hand)
  missing=Cnt(roles[lot])-h
  if not missing:return True
  return sum(missing.values())==1 and set(missing)<=set('NS') and h['T']>roles[lot].count('T')
 def dist(h,lot):
  return next(n for n in range(6) if any(match(h+''.join(c),lot) for c in itertools.combinations_with_replacement('NVAST',n)))
 rows=[]
 for case,hand,draw,people,expect in [('Page','NVASTNN','NV',2,[0]),('One short','NASSTSS','ST',2,[1]),('No match','SSSSSSS','SS',3,[4]),('Portion only','AAAVNNN','SS',2,[1])]:
  h=hand+draw
  assert len(hand)==7 and len(h)==9
  d=[dist(h,lot) for lot in list(roles)[:people+1]]
  assert d[0]==expect[0],(case,d)
  if case=='Portion only':assert d[1]==0 and d[0]>0
  if case in ('One short','No match'):assert min(d)>=expect[0]
  rows.append((case,people,d))
 assert match('TVAST','Pentateuch') and not match('TTAST','Pentateuch')
 snippet=' '.join(A[3][2])
 assert all(x in snippet for x in ['Portion','One short','No set','Record','Reveal','Activate','End','Redeem','Letter'])
 assert not any(a['label'] in snippet.upper().split() for a in allcards if a['id'] and a['deck']=='lots')
 assert all(k not in snippet for k in ('Pentateuch','BUILD','GRACE','EARTH','MIGHTY','KEEPER','ELDER'))
 assert 'With two players, skip' in ' '.join(A[7][2]) and 'Empty Wreath' in ' '.join(A[7][2])
 assert 'Hold' not in A[3][1]
 print(rows);return rows
if __name__=='__main__':
 q=run();q['cases']=situations()
 (C/'checked-guides.json').write_text(json.dumps(q,indent=2))

