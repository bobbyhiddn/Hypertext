from compose import *
def word(k,im,f):
 full,rows,reason=lines_of(im,k)
 if k not in ('w019','w065'):full[3]-=2
 if rows:full=[full[0],min(z[1] for z in rows)-1,full[2],max(z[3] for z in rows)+1]
 blocks=reflow(im,rows,f) if rows else []
 if not blocks and not reason:reason='spacing'
 d=2 if k=='w076' else 0
 t=449-d;b=529-d
 head=ink(im,[306,t,455,469-d//2],149)
 total=sum(a[2] for a in spare(im));used=0
 hh=height(head)*f
 if blocks:
  required=hh+3+sum(max(map(height,r))*f for r in blocks)+2.5*(len(blocks)-1)+4
  used=max(0,ceil(required-(b-t)))
  if used>total:reason='height'
 trial=used
 if reason:
  # Unbroken gauge deliberately extends beyond the inner width. No refitting.
  blocks=[[full]]
  used=max(0,ceil(hh+4+height(full)*f+2-(b-t)))
 need=used;cuts=moves(im,used)
 if cuts is None:
  # Height of the underlying rows retained. Only blank margins may move.
  cuts=moves(im,total)
 extra=sum(y-x for x,y in cuts)
 ops,T,B=paper_shift(im,cuts,t,b)
 hs=[max(map(height,r))*f for r in blocks]
 gap=2.5 if len(blocks)>1 else 0
 room=B-T-sum(hs)-hh-gap*(len(hs)-1)
 if room<1:print('TIGHT',k,f,room,need,total)
 pad=room*.25
 ops.append(centered(head,380,T+pad,f))
 y=T+pad+hh+room*.5
 inkops=[]
 for h,line in zip(hs,blocks):
  w=(sum(map(width,line))+(len(line)-1)*5)*f
  X=380-w/2
  for q in line:
   inkops.append(centered(q,X+width(q)*f/2,y+0.5*(h-height(q)*f),f))
   X+=(width(q)+5)*f
  y+=h+gap
 ops.extend(inkops)
 return dict(op=ops,reason=reason,base=[stats[k]['height']],cuts=cuts,extra=extra,need=trial,space=total,lines=len(blocks) if not reason else len(stats[k]['bands']),body=inkops,area=[T,B])
def test():
 c=Counter()
 for k in stats:
  im=get(k)
  for f in [1.15,1.2]:
   p=word(k,im,f);c[(f,p['reason'])]+=1
   if k in ['w003','w004','w002','w038']:print(k,p['reason'],p['need'],p['space'],p['area'],p['body'])
 print(c)
if __name__=='__main__':test()
