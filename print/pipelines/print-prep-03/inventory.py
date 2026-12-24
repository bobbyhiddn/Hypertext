"""Offline paired card proof. Load only pinned sources and the existing deterministic registers."""
from pathlib import Path
import sys,json,csv,hashlib,traceback
from collections import Counter
from itertools import pairwise
from functools import lru_cache
D=Path(__file__).resolve().parent
H=D.parent
F=H/'format-preview'
G=H/'illustrated/fold-03'
P=H/'print-prep-01'
sys.path[:0]=[str(F/'wordy-study-01'),str(P)]
import wordy as w
from wordy import h,c,v,ok,Image,ImageChops,ImageDraw,ImageFilter
import deck5
from concurrent.futures import ProcessPoolExecutor
def read(p):return json.loads(p.read_text())
def write(p,obj):p.write_text(json.dumps(obj,sort_keys=True,ensure_ascii=False,indent=1)+'\n')
def sha(p):return hashlib.sha256(p.read_bytes()).hexdigest()
def rgb(p):
 with Image.open(p) as im:return im.convert('RGB')
with (P/'source-check.csv').open() as f:inventory={r['id']:r for r in csv.DictReader(f)}
W=[f'w{n:03}' for n in range(1,91)]
L=[f'l{n:03}' for n in range(1,31)]
K=['w003',*w.spec]
rows={q['id']:q for q in read(F/'matched-01/cards.json')['cases']['F20']}
ok(list(rows)==W+L and len(inventory)==122)
def reference(k):
 row=rows[k]
 p=F/row['source']/(row['stem']+'.json')
 ok(sha(p)==row['ledger'])
 return read(p)
def scan(k):
 im=v.master(k)
 a=v.wordcopy(k)
 m={'id':k,'word':a['WORD'],'gr':a['GREEK'],'ot':a['OT_REFS'],'nt':a['NT_REFS']}
 try:
  m['v']=[]
  for j in [1,3]:
   try:
    get=v.pack(k,j);m['v'].append([get(i)['height'] if get(i) else -1 for i in [434,470,500,555]])
   except Exception as e:m['v'].append(str(e)[:96])
  m['g']=v.ledger(k)
 except Exception as e:m['error']=str(e)[:100]
 for idx,(l,r) in enumerate([(76,502),(534,962)]):
  cc=list(v.components(im,(l,1046,r,1228),126))
  ys=sorted(set(j for bb,pts in cc for i,j in pts))
  gaps=[(i+1,j) for i,j in pairwise(ys) if j>i+1]
  m[str(idx)]=[gaps,[bb for bb,p in cc if bb[1]>=1171 and 5<=bb[2]-bb[0]<=10 and 5<=bb[3]-bb[1]<=10],(ys[0],ys[-1])]
 z=reference(k)
 m['play']=[len(t) for t in z.get('tiles',z.get('records',[]))]
 m['chars']=sum(len(t) for t in a['TRIVIA_BULLETS'])
 return m
if __name__=='__main__':
 with ProcessPoolExecutor(max_workers=4) as pool:b=list(pool.map(scan,['w008']+[k for k in W if k!='w008']))
 write(D/'scan.json',b)
 print(Counter(len(a[i][0]) for a in b for i in '01'))
 for a in b:
  if 'error' in a or not all(isinstance(q,list) for q in a['v']) or a['id'] in ['w008','w004','w003','w013','w023','w090'] or any(len(a[i][0])!=3 for i in '01'):
   print(a['id'],a['word'],a.get('v'),a.get('g'),*[a[i][0] for i in '01'],a.get('error',''))
 print('tightest', sorted((sum(z[0] for z in a['v']),a['id'],a['word'],a['v']) for a in b if all(type(z)==list for z in a.get('v',[1])))[-10:])
 print('most refs',Counter((len(q['ot'].split(' • ')),len(q['nt'].split(' • '))) for q in b))
