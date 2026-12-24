"""Resolve only documented ability contacts, retaining all unrelated source components."""
from register5 import *
edges5={('w010',8):534,('w028',22):598,('w028',33):706,('w041',36):609,
 ('w047',26):572,('w052',8):476,('w076',19):452,('w076',26):866}
def plain5(z):return json.loads(json.dumps(z))
def distinct5(k,cc,parts,skip,evidence):
 if k=='w052':
  note=hover.dot(k,cc,parts)
  require(note['fringe_retained']==4 and {v[0]:v[2] for v in note['cores']}=={19:12,3:152})
  require((249,721,256,738) in [cc[i][0] for i,_,_ in parts[19]])
  evidence['native_dot']=note
  skip.add(21)
 if k=='w054':
  bounds=box(set(p for _,q,_ in cc for p in q))
  require(bounds==(94,691,946,772)==tuple(data['entries'][k]['observation']['body']['box']))
  bevel=(71,775,73,777)
  require(gaps(bounds,bevel)>=21 and original(k)[0].getpixel((72,775))==(78,34,0))
  require([phrase(cc,parts[j])['b'] for j in [6,19,26,29]]==
    [(543,694,588,718),(444,718,494,740),(796,718,847,740),(461,750,509,772)])
  evidence.update(outer=bounds,bevel=bevel,edge_words=[6,19,26,29])
def restore(k):
 pin=read(BASE5/'in-card.json')[k]
 require(pin==plain5(registry(k)),k,'source drift')
 old,h,targets,assignments,lut=trouble(k)
 cc=deepcopy(old);parts=deepcopy(assignments)
 tokens=pin['ability'];seq=sites(k)
 require(set(lut)==set(range(len(cc)))-set(targets) and len(lut)==sum(map(len,parts.values())))
 skip,don,proof=same_role(cc,pin['plans'])
 certify(cc,skip,pin['plans'],proof)
 for row in proof:
  for m in row['matches']:
   i,=[j for j,v in enumerate(cc) if tuple(m['source'])==v[0]]
   m.update(from_word=tokens[lut[i]],to_word=tokens[m['token']],card=k,origin=lut[i])
   require(m['glyph'] in m['from_word'] and m['glyph'] in m['to_word'])
 for j,i,dx,dy in don:parts[j].append((i,dx,dy))
 evidence=dict(card=k,authority='in-card.json',role='ability',source=pin['source'],
  components=len(cc),retained=len(lut),joins=[cc[i][0] for i in targets],windows=[],ledger=pin['ledger'])
 distinct5(k,cc,parts,skip,evidence)
 if k in hard5:
  from borrowed5 import attach
  attach(k,cc,parts,targets,skip,proof,evidence)
 require(skip==set(targets) and set(parts)==set(range(len(tokens))),k,'coverage')
 require(Counter(i for p in parts.values() for i,x,y in p if i<len(old) and not x and not y)==Counter(lut.keys()),k,'original ledger')
 used=set();result=[]
 for j,(line,c,base,l,r) in enumerate(seq):
  tile=phrase(cc,parts[j]);x,y,u,v=tile['b']
  if (k,j) in edges5:
   require(x==edges5[k,j],k,'overhang',j);l=x
  require(abs(l-x)<=3 and abs(r-u)<=3 and y<=c+2 and c<v+2 and v-y<=45,k,j,tokens[j],tile['b'],l,r)
  require(all((i,a,b) not in used for i,a,b in parts[j]))
  used.update(parts[j])
  evidence['windows'].append(dict(index=j,word=tokens[j],registered=seq[j],actual=tile['b'],
    ink=tile['digest'],parts=parts[j]))
  result.append(dict(tile,origin=line,id=j,token=tokens[j],base=base))
 require(' '.join(t['token'] for t in result)==wordcopy(k)['ABILITY_TEXT'])
 require(h['digest']==pin['heading'] and old==trouble(k)[0])
 return dict(h,base=h['b'][3]),result,plain5(proof),plain5(evidence)
