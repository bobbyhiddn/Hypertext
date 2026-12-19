"""Derive auditable, non-overlapping ink runs by geometry. Never rasterize new text."""
from inventory import *
import play
from mapping import extract
from statistics import median
def ability(k):
 if k in ['w003','w004','w008']:
  _,hd,ts,rep,*_=play.tokens(k,'F')
  hd=dict(hd,base=hd['b'][3])
 elif k in ['w013','w023']:hd,ts,rep=extract(k)
 else:hd,ts,rep,_=v.compose(k)
 z=reference(k);old=[q for a in z.get('tiles',z.get('records')) for q in a]
 ok([q['mask'] for q in old]==[q['digest'] for q in [hd,*ts]],k,'mask registry')
 ok(' '.join(q['token'] for q in ts)==v.wordcopy(k)['ABILITY_TEXT']==rows[k]['ability'],k,'ability')
 return hd,ts,rep

def bands(k,im,i):
 l,r,lang,code=[(76,502,'HEBREW','OT'),(534,962,'GREEK','NT')][i]
 card=v.wordcopy(k)
 region=(l,1046,r,1242)
 cc=list(v.components(im,region,126))
 # Retain isolated vowels and punctuation. The beveled edge occupies the outer corners.
 edge=[];usable=[]
 for n,(b,p) in enumerate(cc):
  x,y,u,t=b
  if (t<=1050 or (t<=1059 and t-y<=5)) or (y<1075 and (x<118 or u>460) and i==0) or (y<1075 and (x<652 or u>835) and i==1) or (y>=1227 and (min(im.getpixel(z)[0] for z in p)>=102 or (x<=536 and i and u<=538))):
   edge.append([b,len(p)]);continue
  usable.append(n)
 def bbox(ids):return v.getbb([cc[n][0] for n in ids])
 def rest():return [n for n in usable if n not in assigned]
 assigned=set()
 def consume(ids):
  ok(ids and not assigned.intersection(ids),k,lang,ids);assigned.update(ids)
 headers=[n for n in rest() if cc[n][0][1]<1076]
 consume(headers);head=bbox(headers)
 ok(head[3]<=1094 and head[2]-head[0] in (107,108,109,306,307,308,309,310),k,'head',head)
 def gap(lo,hi):
  ys={y for j in rest() for x,y in cc[j][1]}
  gaps=[(a+1,b) for a,b in pairwise(sorted(ys)) if b>a+1 and lo<=b<=hi]
  return (min(gaps) if lo>1180 else max(gaps)) if gaps else None
 # Bottom of transliteration above the first reference. Preserve trailing marks.
 a=gap(1185,1213)
 ok(a,k,lang,'reference gap')
 foot=a[1]
 refs=[n for n in rest() if cc[n][0][1]>=foot]
 consume(refs)
 seam=gap(1144,1180)
 if seam:
  script=[n for n in rest() if cc[n][0][3]<=seam[0]]
 else:
  # FLOOD has a descender on the right clear of the transliteration at the left.
  ok((k,i)==('w090',1),k,lang,'translit seam')
  script=[n for n in rest() if cc[n][0][1]<1155]
 # At these seams the descenders or raised points sit beside a letter on the next line.
 if not i and k in ('w005','w013'):
  script=[n for n in rest() if cc[n][0][3]<=(1167 if k=='w005' else 1158)]
 if i and k in ('w013','w055','w057'):
  x={'w013':808,'w055':736,'w057':756}[k]
  point,=[n for n in script if cc[n][0][0]==x and cc[n][0][1]>=1157 and len(cc[n][1])<=17]
  script.remove(point)
 consume(script)
 trans=rest();consume(trans)
 ok(len(assigned)==len(usable),k,'cover')
 partitions=[]
 def push(ids,tag,txt):
  f=dict(bb=region,cores=[p for b,p in cc],reg=region,text=txt,role=tag)
  z=v.asset(im,f,ids)
  partitions.append(z)
  return z
 if not i:
  for front,s in enumerate(['HEBREW/','ARAMAIC']):
   push([n for n in headers if (cc[n][0][0]>=287)==bool(front)],'heading'+str(front),s)
 else:push(headers,'heading2',lang)
 push(script,lang,card[lang]);push(trans,lang+'_TRANSLIT',card[lang+'_TRANSLIT'])
 txt=code+' Refs: '+card[code+'_REFS'];fields=txt.split(' • ')
 wrapped=(k=='w090' or k=='w081' and i==0)
 lines=[refs]
 if wrapped:
  lines=[[n for n in refs if (cc[n][0][1]>=1211)==bool(j)] for j in [0,1]]
 num=0;markers=[]
 for j,line in enumerate(lines):
  bullets=sorted((b[0],n) for n in line for b,p in [cc[n]] if 5<=b[2]-b[0]<=10 and 6<=b[3]-b[1]<=11 and 25<=len(p)<=70)
  markers.extend(bullets)
  cuts=[x for x,n in bullets]
  for lo,hi in pairwise([l-1]+cuts+[r]):
   ids=[n for n in line if lo<=cc[n][0][0]<hi]
   if not ids:continue
   ok(num<len(fields),k,code,'splits',len(fields),cuts,bbox(ids))
   s=('• ' if lo in cuts else '')+fields[num]
   push(ids,code+str(num),s);num+=1
 ok(num==len(fields),k,code,'count',num,txt,markers)
 ok(sorted(n for z in partitions for n in z['ids'])==sorted(usable),k,'partition')
 return partitions,edge
def probe(k):
 err=[]
 try:hd,ts,_=ability(k); spans=[round(1.2*v.width(t)) for t in ts];playinfo=[len(spans),max(spans),sum(spans)]
 except Exception as e:err.append('ability '+repr(e)[:125]);playinfo=[]
 im=v.master(k);notes=[]
 for i in [0,1]:
  try:
   fields,edge=bands(k,im,i)
   notes.append(dict(roles=[[z['role'],z['b'],z['text']] for z in fields],edge=edge))
  except Exception as e:err.append(str(i)+' '+repr(e)[:154])
 return dict(k=k,play=playinfo,fields=notes,error=err)
if __name__=='__main__':
 with ProcessPoolExecutor(max_workers=4) as p:b=list(p.map(probe,['w008']+[k for k in W if k!='w008']))
 write(D/'register.json',b)
 issues=[(a['k'],a['error']) for a in b if a['error']]
 print('issues',len(issues),issues[:14])
 print('play',sorted((a['play'][1],a['k']) for a in b if a['play'])[-6:])
 print('largest cut',sorted((n,q,a['k']) for a in b for f in a['fields'] for q,n in f['edge'])[-6:])
 print('max widths',sorted((b[2]-b[0],a['k'],r) for a in b for f in a['fields'] for r,b,t in f['roles'])[-12:])
def stone_excess():
 k='w008';f=v.labels(k)[1]
 ids=[i for i,(x,y,r,b) in enumerate(f['components']) if x>=406 and y>=863 and r<=476 and b<=898]
 ok(len(ids)==4 and sum(len(f['cores'][i]) for i in ids)==542)
 ok(v.getbb([f['components'][i] for i in ids])==[416,865,473,897])
 return ids
def stone_verse(width):
 # The master repeats "they" at the start of its second line. Use the registered,
 # previously checked windows and the exact text from the card record.
 k='w008';title,f=v.labels(k)[:2];im=v.master(k);tiles=[]
 for q in reference(k)['fields']:
  if not q['role'].startswith('ot-') or q['role']=='ot-heading':continue
  x,y,r,b=q['src'];ids=[i for i,(l,u,m,d) in enumerate(f['components']) if l>=x and m<=r and u>=y and d<=b]
  a=v.asset(im,f,ids)
  ok(a['mask'].histogram()[255]==q['count'] and a['b']==q['src'])
  a['text']=q['text'];tiles.append(a)
 ok(' '.join(t['text'] for t in tiles)==v.wordcopy(k)['OT_VERSE_LINE'])
 ok(sorted(stone_excess()+[i for a in tiles for i in a['ids']])==list(range(len(f['cores']))))
 ref=tiles[0];off=v.width(title)+25
 lines=[(off+v.width(ref),26,[(title,0,1),(ref,off,0)])]
 for a in tiles[1:]:lines.append((v.width(a),v.ht(a),[(a,0,0)]))
 if max(x for x,y,z in lines)>width:return
 air=[15,4,4]
 return dict(lines=lines,air=air,height=sum(b[1] for b in lines)+sum(air),intro=1)
