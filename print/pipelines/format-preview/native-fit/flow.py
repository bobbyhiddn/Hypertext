from native import *
def boxof(q):
 a,b,c,d=bb(q);return list((a,b,c,d))
def read_lines(k,im):
 # Broad scan includes the corners and the full interior, not only the narrow ink window.
 x,y,X,Y=62,684-(k=='w076')*2,977,777
 # Inspect beyond the old bottom cutoff. Dark, cool text on a warm brown rule.
 # Luminance alone confuses the brown frame with black glyphs.
 vals=im.crop((x,y,X,Y));w,h=vals.size
 basis=bytearray()
 for i,(r,g,b) in enumerate(vals.get_flattened_data()):
  basis.append(0 if r<=156 and (r-b<=82 or r<94) else 255)
 m=Image.frombytes('L',(w,h),bytes(basis))
 bands=stats[k]['bands']
 if k in ('w047','w054'):bands=bands[:2]+[[42,54]]
 centers=[to_y(469-(k=='w076')+(l+r)/2) for l,r in bands]
 edges=[];cross=[];odds=[];pts=[[] for _ in centers];units=[[] for _ in centers];dust=[]
 for q in components(m,1):
  q=[(i+x,j+y) for i,j in q]
  l,t,r,b=boxof(q)
  # The rails and bevel in the larger scan have no body strokes.
  if not any(im.getpixel(u)[0]<80 for u in q):
   dust.append([l,t,r,b]);continue
  if l<=x or t<=y or r>=X or b>=Y or r-l>178 or b-t>55:edges.append([l,t,r,b]);continue
  hits=[ix for ix,ctr in enumerate(centers) if t<=ctr<b]
  if len(hits)>1:cross.append([l,t,r,b])
  if hits:ix=hits[0]
  else:
   # Dots are above their baseline. Punctuation below the midline is a source of ambiguity.
   ix=min(range(len(centers)),key=lambda j:abs(centers[j]-(t+b-1)*.5))
   if len(q)>4:odds.append([l,t,r,b,ix])
  pts[ix].extend(q);units[ix].append([l,t,r,b])
 rows=[]
 for lm,g in zip(pts,units):
  if not lm:rows.append({});continue
  a,t,r,b=boxof(lm)
  baseline=Counter(u[3] for u in g if height(u)>=12).most_common(1)
  base=baseline[0][0] if baseline else b
  known={p[0] for p in lm}
  gaps=[(i+a,j+a) for i,j in spans([i not in known for i in range(a,r)]) if j-i>=6]
  rows.append(dict(box=[a,t,r,b],base=base,gaps=gaps))
 return dict(centers=centers,cross=cross,edge=edges,odds=odds,ignored=dust,rows=rows),pts,units

if __name__=='__main__':
 allr={}
 for k in stats:
  data,pts,units=read_lines(k,get(k,True));allr[k]=data
  if data['edge'] or data['cross'] or not all(data['rows']) or any(height(r['box'])>41 for r in data['rows']):
   print(k,'cross',data['cross'],'edge',data['edge'][:3], 'ink',[r.get('box',[]) for r in data['rows']])
 print('odds',Counter(tuple([r[2]-r[0],r[3]-r[1]]) for data in allr.values() for r in data['odds']).most_common(18))
 print('max words',[(k,len(content(k).split()),sum(1+len(r.get('gaps',[])) for r in p['rows'])) for k,p in allr.items() if sum(1+len(r.get('gaps',[])) for r in p['rows'])>len(content(k).split())])
 (D/'components.json').write_text(json.dumps(allr))

