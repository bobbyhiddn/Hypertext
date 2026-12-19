"""Independent print evidence. Extract all images in PDF order and check actual positions."""
from catalogue import *
import re,subprocess,tempfile,io
def tool(*args):
 return subprocess.check_output([str(a) for a in args])
def hashes5(d):
 return {p.name:digest(p) for p in d.iterdir()}
def audit5(c):
 directory=MATCH/'print01'
 rec=read(directory/(c+'.json'))
 path=directory/rec['file']
 require(path.name=='Hypertext-'+c+'.pdf' and digest(path)==rec['sha'])
 info=tool('pdfinfo',path).decode()
 require(re.search(r'Pages:\s+30\b',info) and '792 x 612 pts' in info and 'Page rot:        0' in info,info)
 rows=[q.split() for q in tool('pdfimages','-list',path).decode().splitlines()[2:]]
 require(len(rows)==240,len(rows))
 index5=read(MATCH/'cards.json')
 originals={row['id']:row['trim'] for row in index5['cases'][c]}
 originals.update({key:row['trim'] for key,row in index5['backs'].items()})
 text5=tool('pdftotext','-layout',path,'-').decode().split('\f')
 require(len(text5)==31)
 data5=path.read_bytes()
 locs=re.findall(rb'180 0 0 252 (\d+) (\d+) cm',data5)
 require(len(locs)==240,(len(locs),'positions'))
 for x in (612,684,756):require(data5.count(f'{x} 25 m {x} 35 l'.encode())==30,'tick',x)
 require(data5.count(b'612 30 m 756 30 l')==30,'ruler')
 for x in (36,216,396,576,756):
  for y,d in ((54,-1),(558,1)):
   require(data5.count(f'{x} {y+2*d} m {x} {y+9*d} l'.encode())==30,'trim',x,y)
 for y in (54,306,558):
  for a,b in [(26,34),(758,766)]:
   require(data5.count(f'{a} {y} m {b} {y} l'.encode())==30,'trim horizontal')
 del data5
 tally=Counter();mix=[]
 with tempfile.TemporaryDirectory(dir=MATCH) as temp:
  tool('pdfimages',path,Path(temp)/'card')
  images=sorted(Path(temp).glob('card-*.ppm'))
  require(len(images)==240,len(images))
  for i,(p,row,(x,y)) in enumerate(zip(images,rows,locs,strict=True)):
   page=i//8;slot=i%8;sheet=page//2;back=page%2
   require(int(row[0])==page+1 and int(row[1])==i and row[3:6]==['750','1050','rgb'] and row[12:14]==['300','300'],row)
   require(int(x)==36+180*(slot%4) and int(y)==306-252*(slot//4))
   expected=keys5[8*sheet+4*(slot//4)+(3-slot%4 if back else slot%4)]
   target=expected[0]+'000' if back else expected
   with Image.open(p) as src:
    require(src.size==(750,1050) and src.mode=='RGB' and pixels(src)==originals[target],c,page+1,slot,target)
   require(rec['pages'][page][slot]==dict(card=expected,image=target,sha=originals[target],left=int(x),bottom=int(y)))
   s=''.join(text5[page].split())
   require(all(q in s for q in ('+'+c[1:]+'%',f'{sheet+1:02}of15','BACKS' if back else 'FACES','100%','2inches')),(page,s[:200]))
   tally[target]+=1
   if sheet==11 and back:mix.append(target)
 require(tally==Counter(keys5+['w000']*90+['l000']*30))
 require(mix==['l000','l000','w000','w000']+['l000']*4,mix)
 return dict(sha=rec['sha'],images=len(rows),pages=30,reverse=mix)
if __name__=='__main__':
 a=hashes5(MATCH/'print01');require(len(a)==12 and a==hashes5(MATCH/'print02'))
 out={}
 for case in cases:
  out[case]=audit5(case);print(case,out[case]['images'],'OK',flush=True)
 write(MATCH/'verified.json',dict(proofs=out,files=a))
 print('six proofs, 180 pages, 1440 exact physical-size placements, 90 and 30 backs per set')
