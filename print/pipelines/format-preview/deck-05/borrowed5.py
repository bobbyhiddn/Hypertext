"""Isolated raster components from the same edition. No other source, scale or role."""
from search5 import *
# glyph, source key, source token index, exact word, component, target x/y and box.
placed5={
 'w019':[('typ','w021',14,'type',(256,718,299,745),262,718),
         ('b','w072',32,'bottom',(517,741,532,765),291,743)],
 'w020':[('g','w088',31,'Pages',(861,723,875,745),831,722),
         ('T','w016',33,'Tower.',(876,728,892,750),821,742)],
 'w028':[('g','w088',31,'Pages',(861,723,875,745),549,722),
         ('d','w028',10,'add',(741,688,756,712),551,740)]}
@lru_cache(16)
def exact5(card,loc,txt,b):
 require(wordcopy(card)['ABILITY_TEXT'].split()[loc]==txt)
 choices=[g for g,(p,i,s,bb),r,m in options5(card) if (p,i,s,bb)==(card,loc,txt,[b])]
 gl,=choices
 part,=[a for i,s,cl in ranges5(card) if (i,s)==(loc,txt) for a in cl if a[0]==b]
 require(gl in txt and len(part[1])>=90 and all(x in part[2] for x in part[1]))
 return gl,part
def tones5(k,pts):
 pic=original(k)[0];n=len(pts)
 return [[sorted(pic.getpixel(p)[i] for p in pts)[n//d] for i in range(3)] for d in (4,2)]
def attach(k,cc,parts,targets,skip,proof,evidence):
 if k=='w011':
  from descend5 import align5
  return align5(k,cc,parts,targets,skip,proof,evidence)
 require(k in placed5,k,'no complete original match')
 ix=targets[-1];bb,target,f=cc[ix];t=set(target);require(ix not in skip)
 colors=tones5(k,t);all5=set()
 rec=dict(contact=bb,role='ability',matches=[],target_colors=colors)
 for (j,g,x),(letter,card,loc,txt,b,l,y) in zip(goals[k][-1],placed5[k],strict=True):
  token0=disputed[k]['tokens'][j]
  gl,part=exact5(card,loc,txt,b);raw,core,rgba=part
  require(letter==gl==g and gl in token0 and abs(x-l)<=3)
  require((k=='w028' and g=='d' and token0=='cards' and txt=='add') or txt==token0)
  dx=l-b[0];dy=y-b[1]
  moved={(a+dx,v+dy) for a,v in core}
  require(len(moved&t)*100>=len(moved)*80,k,'insufficient agreement')
  pigment=tones5(card,core)
  delta=[max(abs(u-v) for u,v in zip(a,z)) for a,z in zip(pigment,colors)]
  require(delta[0]<=10 and delta[1]<=15,k,gl,delta)
  require(not any(moved&set(cc[m][1]) for m,_,_ in parts[j]))
  all5.update(moved)
  parts[j].append((len(cc),dx,dy));cc.append(deepcopy(part))
  s=cc[-1]
  require(s==part)
  rec['matches'].append(dict(glyph=gl,card=card,sha=edition[card]['source_sha256'],
    source=b,origin=loc,from_word=txt,to_word=token0,token=j,offset=[dx,dy],
    fraction=round(len(moved&t)/len(moved),6),area=len(moved),colors=pigment,delta=delta,
    size=1,mask=phrase([part],[(0,0,0)])['digest']))
 hits=len(all5&t);n=len(t);a=len(all5)
 require(100*hits>=87*n and 200*hits>=87*(a+n) and abs(a-n)<=.08*n,k,'coverage or ink weight',a,n)
 require(max(abs(s-v) for s,v in zip(box(all5),bb))<=2,k,'contact extent')
 rec.update(coverage=hits/n,overlap=2*hits/(a+n),weight=a/n)
 proof.append(rec);skip.add(ix)
 evidence['matched']=rec
if __name__=='__main__':
 from batch4 import save
 for k in placed5:
  try:
   h,t,proof,e=compose(k)
   r=proof[-1];print(k,'coverage',round(r['coverage'],4),'weight',round(r['weight'],4),[m['delta'] for m in r['matches']])
   a,b=save((None,k,False));print(k,len(a),b[:2])
  except Exception as exc:print('check',k,repr(exc))
