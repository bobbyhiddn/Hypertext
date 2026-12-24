"""Read-only diagrams and ambiguous whitespace diagnostics. No cut, no cropping for reuse."""
from common import *
def planes(k):
 im=source(k);d,_,_=read_lines(k,im);m=prior16[k]
 # Keep whole disputed components out of both rows.
 blocked=d['cross'][:]
 if k=='w052':blocked.append([247,691,273,741])
 if k=='w054':blocked.append([794,693,821,742])
 # Match the original mask exactly. Omit disputed components as a whole,
 # never their neighbours just because their rectangular hulls intersect.
 uncertain=list(d['cross'])
 if k=='w052':uncertain += [[250,694,270,720],[249,721,256,738]]
 if k=='w054':uncertain += [[806,697,819,718],[796,718,813,739]]
 d,ink,units=read_lines(k,im)
 remaining=[]
 for ix,row in enumerate(ink):
  mask=Image.new('L',im.size,255)
  ImageDraw.Draw(mask).point(row,fill=0)
  sub=[[(x+62,y+680) for x,y in q] for q in components(mask.crop((62,680,977,777)),1)]
  assert sorted([list(bb(q)) for q in sub])==sorted(units[ix]),(k,ix)
  remaining.append([xy for part in sub if list(bb(part)) not in uncertain for xy in part])
 assert all(b in sum(units,[]) for b in uncertain)
 for ix,(c,boxes) in enumerate(m['sites']):
  baseline=m['bases'][ix]
  js=[(l,r) for l,t,r,b in blocked if t<=c<b]
  good=remaining[ix]
  yield ix,c,boxes,js,baseline,good
def show():
 pic=Image.new('RGB',(934,16*111),'#fffdfa')
 for ix,k in enumerate(prior16):
  im=source(k);y=111*ix
  pic.paste(im.crop((59,684,971,776)),(11,y+15))
  dr=ImageDraw.Draw(pic)
  dr.text((12,y),k+'  '+cards[k]['label'],fill='black')
  for j,c,boxes,skip,b,good in planes(k):
   xx={x for x,y in good}
   spans0=[(a,r) for a,r in spans([i not in xx for i in range(970)]) if r-a>=4]
   for (a,r),(l,e) in zip(boxes,boxes[1:]):
    x=(r+l)//2
    ok=next(((start,end) for start,end in spans0 if start<=x<end),None)
    near=any(u-3<=x<v+3 for u,v in skip)
    if not ok and not near:print(k,j,x,'gap',[(start,end) for start,end in spans0 if abs(x-start)<7 or abs(x-end)<7])
    dr.line((x-48,c+y-671,x-48,c+y-665),fill='#178786' if ok else 'red')
  if ix in [7,15]:
   pic.crop((0,y-111*7,934,y+111)).save(here/f'uncut{ix}.png')
if __name__=='__main__':show()
