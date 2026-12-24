"""Produce a separate print and native image and ledger per design. No partial exports."""
from word4 import *
from concurrent.futures import ProcessPoolExecutor
from traceback import format_exc
from collections import Counter
def save(opt):
 d,k,commit=opt
 good=[];bad=[]
 for g in (15,20):
  for v in 'DEF':
   tag=f'{k}-{g}{v}'
   try:
    out,trim,z=render(k,g,v)
    if z['held']:
     bad.append([tag,'contrast',len(z['held']),z['held'][:2]])
     continue
    if commit:
     z.update(breaks=compose(k)[3])
     out.save(d/(tag+'-native.png'),compress_level=2)
     trim.save(d/(tag+'.png'),dpi=(300,300),compress_level=3)
     write(d/(tag+'.json'),z)
    good.append([tag,z['end'],min(z['gaps'])])
   except Exception as e:bad.append([tag,repr(e)[:180],format_exc().splitlines()[-5:-3]])
 if good and commit:original(k)[1].save(d/(k+'-original.png'),dpi=(300,300),compress_level=3)
 return good,bad
def batch(folder,keys,commit):
 d=root/folder;d.mkdir()
 with ProcessPoolExecutor(max_workers=4) as pool:
  results=list(pool.map(save,[(d,k,commit) for k in keys]))
 good=[z for a,b in results for z in a];bad=[z for a,b in results for z in b]
 print('tested',len(good),'holds',len(bad),Counter(a[0][:4] for a in bad))
 write(d/'results.json',dict(good=good,bad=bad))
 for k in sorted(set(a[0][:4] for a in bad))[:28]:
  row=next(a for a in bad if a[0].startswith(k));print(row[0],str(row[1:])[:155])
if __name__=='__main__':
 subset=dict(pilot=simple,more=[k for k in more if k!='w057'],contacts=joins,all=sorted(pending))
 batch(sys.argv[1],subset.get(sys.argv[2],sys.argv[2].split(',')),len(sys.argv)==3)
