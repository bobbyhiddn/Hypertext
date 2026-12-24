"""One authoritative face at each size and layout, with versioned source input."""
import sys
from pathlib import Path
MATCH=Path(__file__).resolve().parent
sys.path.insert(0,str(MATCH.parent/'deck-05'))
from deck5 import *
from proof import Canvas,ImageReader,HexColor,fm
from functools import cache
import csv
PINNED={'box-02':'5bfec2b41e37b02c','deck-03':'cacde0757a70ef94','deck-04':'6d438bbaf295b51a','deck-05':'f0985d6061ea257c'}
cases=[f'{v}{g}' for g in (15,20) for v in 'DEF']
keys5=[f'w{i:03}' for i in range(1,91)]+[f'l{i:03}' for i in range(1,31)]
def origin5(k):
 if k.startswith('l'):return 'deck-03','lots'
 if k in ('w003','w004','w008'):return 'box-02','trial'
 if k in ('w013','w023'):return 'deck-03','words'
 if k in cohort5:return 'deck-05','cards'
 return 'deck-04','cards'
def stamp5(k,case):
 return k+'-'+case[1:]+case[0]
@cache
def seal5(s):
 p=F/s/'manifest.json'
 require(digest(p).startswith(PINNED[s]),s,'seal')
 return read(p)['outputs'] if s=='box-02' else read(p)
def checked5(s,p):
 home0={'box-02':Path('/home/cap'),'deck-03':F}.get(s,F/s)
 require(digest(p)==seal5(s)[str(p.relative_to(home0))],s,p)
def load5(k,case):
 unit,num=origin5(k);tag=stamp5(k,case)
 stem=F/unit/(num+'01')
 for tail in ('.json','.png','-native.png'):
  checked5(unit,stem/(tag+tail))
  checked5(unit,F/unit/(num+'02')/(tag+tail))
 z=read(stem/(tag+'.json'));g=int(case[1:])
 require((k,case[0],g)==(z['card'],z['layout'],z['gain']),k,case)
 require(z['source']==edition[k] and z['approved'] is False and z['physical'] is None)
 require(not z.get('held') and not issues(z.get('audit',[])),k,case)
 im=Image.open(stem/(tag+'-native.png')).convert('RGB')
 tr=Image.open(stem/(tag+'.png')).convert('RGB')
 require(im.size==(1024,1536) and tr.size==(750,1050))
 require(pixels(im)==z['native'] and pixels(tr)==z['trim']==pixels(cropprint(print_fit(im))),tag)
 e=dict(id=k,case=case,label=edition[k]['label'],source=str(stem.relative_to(F)),stem=tag,
        native=z['native'],trim=z['trim'],front=digest(stem/(tag+'.png')),ledger=digest(stem/(tag+'.json')))
 if k[0]=='w':
  c=wordcopy(k)
  ts=[a for line in (z['tiles'] if 'tiles' in z else z['records']) for a in line]
  require(' '.join(a['word'] for a in ts)=='ABILITY '+c['ABILITY_TEXT'],tag)
  require(all(a['scale']==1+g/100 for a in ts) and min(z['gaps'])>=4,tag)
  entry=z.get('three_facts',z.get('fixed'))
  entries=entry['facts'] if type(entry)==dict else entry[-3:]
  facts=[t.get('wording',t.get('text')) for t in entries]
  require(len(facts)==3 and facts==selected[k]['facts']==c['TRIVIA_BULLETS'],k)
  require(pixels(im.crop((0,0,1024,630)))==pixels(original(k)[0].crop((0,0,1024,630))),k)
  e.update(gap=min(z['gaps']),facts=len(facts),ability=c['ABILITY_TEXT'],contacts=len(z['contacts']))
 else:
  rule0=edition[k]['rules'];n=len(rule0['composition'])
  require(n==rule0['cards'] and z['joins']==n-1 and selected[k]['facts']==[],k)
  require(all(q['scale']==1+g/100 for q in z['rewards']),tag)
  e.update(facts=0,slots=n,joins=n-1)
 return e
def one5(k):
 im,pr=original(k)
 return [load5(k,c) for c in cases]
def catalogue():
 require(set(keys5)==set(edition)-{'w000','l000'} and len(keys5)==120)
 with ProcessPoolExecutor(max_workers=4) as worker:records=[q for row in worker.map(one5,keys5) for q in row]
 data5={c:[r for r in records if r['case']==c] for c in cases}
 for c,rs in data5.items():
  require([q['id'] for q in rs]==keys5)
  totals=[sum(q.get(m,0) for q in rs) for m in ('facts','slots','joins')]
  require(totals==[270,170,140],c,totals)
  print(c,len(rs),totals,min(q['gap'] for q in rs if 'gap' in q))
 require(len(records)==720)
 backs={}
 for k in ['w000','l000']:
  info=edition[k]
  require(info['role']=='back' and digest(R/info['print'])==info['print_sha256'])
  im=Image.open(R/info['print']).convert('RGB');back=cropprint(im)
  require(im.size==(825,1125) and back.size==(750,1050) and pixels(back)==data['entries'][k]['trim'])
  dst=MATCH/(k+'.png')
  if dst.exists():require(pixels(Image.open(dst))==pixels(back))
  else:back.save(dst,dpi=(300,300))
  backs[k]=dict(file=dst.name,trim=pixels(back),sha=digest(dst),master=info['print_sha256'])
 item=dict(controls=PINNED,cases=data5,backs=backs)
 p=MATCH/'cards.json'
 if p.exists():require(read(p)==item)
 else:write(p,item)
 print('verified',len(records),'layouts, both backs',digest(p)[:16])
if __name__=='__main__':catalogue()
