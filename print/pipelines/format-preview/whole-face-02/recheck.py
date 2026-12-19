from pathlib import Path
p=Path('spans_review.py')
s=p.read_text()
s=s[:s.index(' from margin_scan')] + """ # Match the original mask exactly. Omit disputed components as a whole,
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
""" +s[s.index(' for ix,(c,boxes)'):]
s=s[:s.index('  good=[]')]+"  good=remaining[ix]\n"+s[s.index('  yield ix,c,boxes'):]
p.write_text(s)
