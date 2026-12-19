import csv,json,collections,hashlib,re
from pathlib import Path
base=Path('/home/cap/deliveries/hypertext/print-prep-02')
rows=list(csv.DictReader((base/'cards.csv').open()))
def assess(row):
 k=row['Key']
 f=base/'run01/checks'/(k+'.json')
 d=json.loads(f.read_text())
 assert d['id']==k and d['gain']==20
 lines=[' '.join(t['word'] for t in line) for line in d['ability'][1:]]
 assert ' '.join(lines)==d['card']['ABILITY_TEXT'],k
 g=d.get('geometry',{})
 assert all(t['scale']==1.2 for l in d['ability'] for t in l)
 # Proof 02 reused four studies. Read their actual rule locations from the study inputs.
 if not g:
  if k=='w003':
   assert '101,448,954' in (base.parent/'format-preview/mighty-parchment-01/paper_stock.py').read_text()
   bounds=[(min(t['placed'][1] for t in l),max(t['placed'][3] for t in l)) for l in d['ability'][1:]]
   cut,=[i for i in range(1,len(bounds)) if bounds[i-1][1]<954<bounds[i][0]]
  else:
   import ast
   module=ast.parse((base.parent/'format-preview/wordy-study-01/wordy.py').read_text())
   spec,=[ast.literal_eval(s.value) for s in module.body if isinstance(s,ast.Assign) and any(getattr(t,'id',None)=='spec' for t in s.targets)]
   ends,at,_,_,_=spec[k]
   assert ends==[sum(map(len,d['ability'][1:i+2])) for i in range(len(lines))]
   cut=ends.index(at)+1
  g={'split':cut,'fixed':None}
 assert isinstance(g['split'],int) and 0<=g['split']<len(lines)
 split=g.get('split')
 j=split or 0

 return (k,row['Card'],g.get('axis'),g.get('cross'),g.get('fixed'),split,('check study' if split is None else 'absent' if not j else 'sentence' if re.search(r'[.!?][”"]?$',lines[j-1]) else 'clause' if lines[j-1][-1] in ';:' else 'within sentence'),lines[j-1] if j else '',lines[j] if j else '',hashlib.sha256(f.read_bytes()).hexdigest())
rr=[assess(r) for r in rows if r['Key'].startswith('w')]
assert len(rr)==len(set(r[0] for r in rr))==90
print('types',collections.Counter(r[6] for r in rr),'axes',collections.Counter(r[2] for r in rr),'crossbars',len(set(r[3] for r in rr if r[3])))
print('crossbars',min(r[3] for r in rr if r[3]),max(r[3] for r in rr if r[3]))
print('exceptions',[(r[1],r[4]) for r in rr if r[4]])
dest=Path(__file__).resolve().parent
with (dest/'proof02-divider-review.csv').open('w',newline='') as f:
 out=csv.writer(f)
 out.writerow('Key,Word,Old axis if adaptive,Old crossbar if adaptive,Spanning verse (1 OT 3 NT),Rule after line,Boundary,Line above,Line below,Proof 02 record SHA256'.split(','))
 out.writerows(rr)
print('ARK',next(z[6:9] for z in rr if z[1]=='ARK'))
print('NAKED',next(z[6:9] for z in rr if z[1]=='NAKED'))

