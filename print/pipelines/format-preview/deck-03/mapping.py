"""Find original ability runs. A gap is a candidate break only across intact components."""
from stock import *
from ink import carriers,phrase,same_role
from collections import Counter,defaultdict
rows=read(F/'native-fit/components.json')
contacts=read(F/'whole-face-03/contacts.json')['contacts']
def scan(k):
 im=original(k)[0];z=rows[k]
 band=data['entries'][k]['observation']['body']['box']
 l,t,r,b=band
 # Restrict the core to the printed field. Exclude the warm bevel, as in the original census.
 cut=(62,682 if k=='w076' else 684,977,min(777,max(b+2,max(u['box'][3] for u in z['rows'])+1)))
 maskim=im.copy();seg=im.crop(cut)
 ink=Image.new('RGB',seg.size)
 ink.putdata([c if c[0]-c[2]<=82 or c[0]<94 else (255,255,255) for c in seg.getdata()])
 maskim.paste(ink,cut[:2])
 cc=carriers(maskim,cut)
 cc=[(bb,q,rgba) for bb,q,rgba in cc if any(im.getpixel(p)[0]<80 for p in q)]
 heads=data['entries'][k]['observation']['heading']['box']
 x,y,u,v=heads
 hc=carriers(im,(x-4,y-2,u+4,min(v+2,cut[1])))
 hc=[(bb,q,rgba) for bb,q,rgba in hc if any(im.getpixel(p)[0]<80 for p in q)]
 h=phrase(hc,[(i,0,0) for i in range(len(hc))])
 require(max(abs(a-b) for a,b in zip(h['b'],heads))<=2,(k,h['b'],heads))
 return cc,h
def sites(k):
 data0=rows[k]
 if k in disputed:
  q=disputed[k]
  return [(j,c,q['bases'][j],l,r) for j,(c,parts) in enumerate(q['sites']) for l,r in parts]
 seq=[]
 for j,q in enumerate(data0['rows']):
  l,t,r,b=q['box'];c=data0['centers'][j]
  for a,z in zip([l]+[v for _,v in q['gaps']],[v for v,_ in q['gaps']]+[r]):
   seq.append((j,c,q['base'],a,z))
 return seq
def assign(k,cc,skip):
 regions=sites(k);parts=defaultdict(list);hit={}
 for i,(bb,q,f) in enumerate(cc):
  if i in skip:continue
  l,t,r,b=bb
  # Maximize full intersection with the registered run and its text baseline.
  # Marks above the x-height stay on the nearest relevant word of that line.
  j=min(range(len(rows[k]['centers'])),key=lambda j:abs((t+b-1)/2-rows[k]['centers'][j]))
  candidates=[(min(r,z)-max(l,a),nr) for nr,(ii,c,base,a,z) in enumerate(regions) if ii==j]
  overlap,site=max(candidates)
  require(overlap>0 and len([n for val,n in candidates if val>1])==1 or (overlap==1 and r-l==1),k,'unassigned',bb,j)
  parts[site].append((i,0,0));hit[i]=site
 return parts,hit
if __name__=='__main__':
 for k in words:
  try:
   cc,h=scan(k)
   cross={i for i,((l,t,r,b),q,f) in enumerate(cc) if sum(t<=v<b for v in rows[k]['centers'])>1}
   if k in disputed:print(k,'joins',[(i,cc[i][0],len(cc[i][1])) for i in cross])
   require(k in disputed or not cross,k)
   pts,lookup=assign(k,cc,cross)
   seq=sites(k)
   for j,(line,c,base,l,r) in enumerate(seq):
    if k in disputed:continue
    unit=phrase(cc,pts[j]);a,y,x,b=unit['b']
    require(abs(a-l)<=2 and abs(r-x)<=2 and y<=c+2 and c<b+2 and b-y<=45,k,'site',j,(a,y,x,b),l,r)
  except Exception as e:print('hold',k,e)
manual={
 'w023':[[[279,693,310,737],[['p',2,[542,693,556,716],296,693],['th',13,[700,714,727,737],279,714]]]],
}
@lru_cache(4)
def extract(k):
 cc,h=scan(k)
 seq=sites(k);copy=wordcopy(k)['ABILITY_TEXT']
 if k in disputed:
  require(k in manual,k,'unresolved')
  tokens=disputed[k]['tokens']
 else:tokens=copy.split()
 require(len(tokens)==len(seq) and ' '.join(tokens)==copy,k,'unverified token map')
 skip,donors,proof=same_role(cc,manual.get(k,[]))
 parts,assigned=assign(k,cc,skip)
 for entry in proof:
  require(entry['coverage']>=.87 and entry['overlap']>=.87 and min(z['fraction'] for z in entry['matches'])>=.80,'donor match')
  for match in entry['matches']:
   parent=next(i for i,(bb,p,a) in enumerate(cc) if list(bb)==list(match['source']))
   word=tokens[assigned[parent]]
   match['from_word']=word;match['to_word']=tokens[match['token']]
   require(match['glyph'] in word and match['glyph'] in match['to_word'])
 for z,i,dx,dy in donors:parts[z].append((i,dx,dy))
 require(sum(map(len,parts.values()))==len(cc)-len(skip)+len(donors))
 tiles=[]
 for j,(line,c,base,l,r) in enumerate(seq):
  t=phrase(cc,parts[j]);a,u,x,b=t['b']
  if (k,j)==('w023',3):
   # Registered midline starts after the left tip of the capital T.
   require((a,u,x,b)==(384,686,441,710) and tokens[j]=='That' and l==388);l=a
  require(abs(a-l)<=3 and abs(r-x)<=3 and u<=c+2 and c<b+2 and b-u<=45,k,'site',j,(a,u,x,b),l,r)
  t.update({'origin':line,'id':j,'token':tokens[j],'base':base});tiles.append(t)
 return dict(h,base=h['b'][3]),tiles,proof
