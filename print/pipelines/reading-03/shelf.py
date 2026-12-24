"""Bind the offline comparison to lossless RGB trims, decks and the observer's key."""
from hands import *
from concurrent.futures import ThreadPoolExecutor
def link(p):
 r=str(p.resolve().relative_to(H))
 need(p.is_file(),p)
 return '../'+r
def item(k):
 base=picture(k,'C')
 root=D/'christmas'
 file=root/(k+'.png')
 if file.exists():need(rgb(Image.open(file))==rgb(base),file)
 else:base.save(file,dpi=(300,300))
 paths={'C':'christmas/'+file.name}
 checks={'C':rgb(base)}
 for c in case:
  p,d=source(k,c)
  im=picture(k,c)
  need(rgb(im)==case[c][k]['trim'])
  paths[c]=link(p)
  checks[c]=rgb(im)
 row=dict(id=k,name=label(k),paths=paths)
 return row,checks
def bind():
 sealed()
 need(len(old)==122 and set(case)==set(codes)-{'C'})
 (D/'christmas').mkdir(exist_ok=True)
 keys=[f'{l}{i:03d}' for l,n in [('w',90),('l',30)] for i in range(1,n+1)]
 need(all(set(v)==set(keys) for v in case.values()))
 with ThreadPoolExecutor(max_workers=4) as pool:
  results=list(pool.map(item,keys))
 cards=[a for a,b in results]
 references={a['id']:b for a,b in results}
 need(len(set(v for a in cards for v in a['paths'].values()))==840)
 save(D/'pixel-record.json',references)
 key=load(D/'hands01/key.json')
 checks=load(D/'hands-check.json')
 for i,r in key.items():
  need(sha(D/'hands01'/r['file'])==r['sha']==checks['files'][r['file']])
 proofs=load(N/'together.json')
 decks={}
 for c in case:
  file=M/'print01'/('Hypertext-'+c+'.pdf')
  need(sha(file)==proofs['cases'][c]['sha'])
  decks[c]=dict(path=link(file),mb=round(file.stat().st_size/1000000))
 data=dict(cards=cards,decks=decks,hands=key)
 content='const shelf = '+json.dumps(data,ensure_ascii=False,sort_keys=True,separators=(',',':'))+';\n'
 out=D/'shelf.js'
 if out.exists():need(out.read_text()==content)
 else:out.write_text(content)
 print('Ready',len(cards),'cards, 840 exact RGB files, 6 linked decks and 7 trial keys.')
if __name__=='__main__':bind()
