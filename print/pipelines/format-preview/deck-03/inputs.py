"""Bind measured coordinates to this particular deck. No calls to the image pipeline."""
import sys,json,hashlib,csv
from pathlib import Path
home=Path(__file__).resolve().parent
F=home.parent
sys.path.insert(0,str(F/'box-02'))
from base import *
from PIL import ImageOps
study=F/'whole-face-03/run-03'
words=read(F/'whole-face-02/words.json')
lots=read(F/'whole-face-02/lot-checks.json')
rough=read(F/'whole-face-01/lots.json')
disputed=read(F/'whole-face-01/unresolved.json')
def datum(k,g):
 q=read(study/f'{k}-{g}/limits.json')
 require(q['source_sha256']==edition[k]['source_sha256'] and q['id']==k and q['gain']==g,(k,g,'measurement drift'))
 return q
def wordcopy(k):
 path=(R/edition[k]['source']).parents[1]/'card.json'
 require(digest(path)==edition[k]['recipe']==selected[k]['source_sha256'],k,'changed copy')
 c=trivia.print_record(read(path))['content']
 trivia.verify(selected[k]['facts'],c['TRIVIA_BULLETS'])
 return c
def blank_runs(im,box,level=140,light=False,axis=1):
 m=im.crop(box).getchannel('R').point(lambda r:255 if (r>level if light else r<level) else 0)
 return intervals(m.getprojection()[axis],box[axis],0)
def intervals(data,start,value=1):
 runs=[]
 for i,x in enumerate(data,start):
  if bool(x)==bool(value):
   if not runs or i!=runs[-1][1]:runs.append([i,i])
   runs[-1][1]+=1
 return runs
def scan():
 keys=set(edition)
 require(keys==set(lots)|set(words)|{'w000','l000'} and len(keys)==122)
 require(set(selected)==keys-{'w000','l000'})
 files=[sources/'edition.json',F/'trivia-01/selection.json',F/'trivia-01/trivia.py',F/'whole-face-02/words.json',F/'whole-face-02/lot-checks.json',F/'whole-face-01/lots.json',F/'whole-face-01/unresolved.json',F/'native-fit/components.json',F/'whole-face-03/regions.json',F/'whole-face-03/contacts.json',R/'package/hypertext/tgc/processor.py']
 files+=sorted(T.glob('*.py'))+sorted((F/'box-02').glob('*.py'))
 seen={};stats=[]
 for k in sorted(keys):
  a=edition[k]
  im=Image.open(R/a['source']).convert('RGB')
  for field in ('source','print'):
   require(digest(R/a[field])==a[field+'_sha256'],k,field)
  old=Image.open(R/a['print']).convert('RGB')
  require(old.size==(825,1125) and cropprint(old).size==(750,1050))
  z={'native':list(im.size),'trim':pixels(cropprint(old)),'raw':a['source_sha256'],'print':a['print_sha256'],'label':a['label']}
  seen[k]=z
  if a['role']=='back':
   z.update(status='unchanged back')
   continue
  require(im.size==(1024,1536) and pixels(print_fit(im))==pixels(old),k,'print')
  q=[datum(k,g) for g in (15,20)]
  files +=[study/f'{k}-{g}/limits.json' for g in (15,20)]
  require(q[0]['observations']==q[1]['observations'],k,'inputs')
  z.update(observation=q[0]['observations'],status='source only',forecast={str(row['gain']):row['measurements'] for row in q})
  o=z['observation']
  if k in lots:
   r=a['rules'];n=r['cards']
   require(len(r['composition'])==n==o['slots'] and not selected[k]['facts'])
   require(o['missing_after']==([4] if k=='l019' else []) and len(o['plus'])==n-1-len(o['missing_after']))
   z['slots']=n;z['joins']=len(o['plus'])
   z['ribbon_blanks']=blank_runs(im,o['rewards']['second']['box'],115,True,0)
   z['slot_air']=[lots[k][str(g)]['diagram']['sign_air'] for g in (15,20)]
  else:
   c=wordcopy(k);z['recipe']=a['recipe']
   require(o['pips']==15 and all(c[x]==v for x,v in o['counts'].items()),k,'pips')
   z['fact_count']=len(c['TRIVIA_BULLETS']);z['unresolved_in_first_study']=k in disputed
   z['vertical_air']={name:blank_runs(im,b,lev) for name,b,lev in [
    ('play',(85,652,953,771),130),('OT',(82,790,954,899),125),('NT',(82,922,954,1003),125),
    ('scripts',(92,1049,486,1225),119),('greek',(543,1049,933,1225),119),('facts',(88,1285,955,1431),105)]}
  stats.append([k,a['label'],z.get('fact_count',0),z.get('slots',0),z.get('joins',0),*[row['measurements'].get('remaining','') for row in q],*z.get('slot_air',['','']),k in disputed])
 print('files',len(files),'native and print',len(seen),'both backs',[(k,seen[k]['native']) for k in ['l000','w000']])
 print('facts slots joins',*[sum(x[i] for x in stats) for i in (2,3,4)])
 return {'pins':{str(p.relative_to(F)):digest(p) for p in files},'entries':seen},stats
if __name__=='__main__':
 dest=Path(sys.argv[1]);dest.mkdir()
 manifest,rows=scan()
 write(dest/'inventory.json',manifest)
 with open(dest/'source-spacing.csv','w') as f:
  w=csv.writer(f);w.writerow('key name facts slots joins unused15_forecast unused20_forecast plus_air15 plus_air20 prior_contact'.split());w.writerows(rows)
