"""Keep each plus intact while giving both arms clear coverage on the print grid."""
from stock import *
def tune(im,out,rec):
 slots=[r for r in rec if r['text']=='+']
 others=[r for r in rec if r['text']!='+']
 saved=[list(r['dst']) for r in slots]
 blank=out.copy()
 for z in slots:
  l,t,r,b=z['dst']
  # Bare diagram paper immediately above and below each moved stroke.
  strip=out.crop((l,t-3,r,t))
  require(strip.getchannel('R').getextrema()[0]>170,'ink above sign')
  blank.paste(strip.resize((r-l,b-t)),(l,t))
 def score(pr,z):
  a=pr.crop(trimbox(z));m=mask(a,145);p=m.getbbox()
  if p is None:return (0,0,0,0)
  return (int(a.getchannel('R').getextrema()[0]<110),min(p[2]-p[0],p[3]-p[1]),m.histogram()[-1],p[2]-p[0]+p[3]-p[1],-a.getchannel('R').getextrema()[0])
 def put(img,q,b):
  img.paste(im.crop(q['src']),tuple(b[:2]))
 best=[None]*len(slots)
 for u,v in [(i,j) for i in range(-2,3) for j in range(-2,3)]:
  test=blank.copy()
  for q,b in zip(slots,saved):put(test,q,translate(b,u,v))
  pr=cropprint(print_fit(test))
  for j,(q,b) in enumerate(zip(slots,saved)):
   pick=translate(b,u,v)
   if any(gaps(pick,p['dst'])<4 for p in others):continue
   choice=(score(pr,pick),-abs(u)-abs(v),pick)
   if best[j] is None or choice>best[j]:best[j]=choice
 out.paste(blank,(0,0))
 for j,(q,b) in enumerate(zip(slots,saved)):
  require(best[j],'no placement',q)
  q['dst']=best[j][-1]
  q['nudge']=[q['dst'][v]-b[v] for v in (0,1)]
  put(out,q,q['dst'])
