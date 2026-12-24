from columns import *
from audit import strength
def spans2(b):return b[2]-b[0],b[3]-b[1]
def panel_limit(k):
 if k=='w057':return 795
 if k=='w014':return 819
 return min(1021,labels(k)[3]['b'][3]-2)-columns(k)[1]-space(k)-2
def layers(out,k,v,start):
 im=original(k)[0];label=labels(k);art=[];lines=[];paints=ImageDraw.Draw(out)
 edges=[]
 def put(z,x,y,j,i):
  rec=stamp(out,z,x,y)
  rec.update(members=z.get('ids',list(range(len(z['components']))) if 'components' in z else []),group=j,row=i)
  art.append((z,rec))
 def column(a,l,j):
  bottom=min(1021,label[3]['b'][3]-2)
  extra=bottom-start-a['height'];require(extra>=0,k,extra)
  n=len(a['lines'])
  spacing=min(10*(n-1),extra)
  y=start;rows=[]
  for i,(w,h,seq) in enumerate(a['lines']):
   dx=(a['width']-w)//2 if v=='D' or i<a['intro'] else 0
   x=l+dx
   if i and i==a['intro']:
    prev=rows[-1][-1]
    if y-prev>=10:
     paints.line((l+6,(prev+y)//2,l+a['width']-6,(prev+y)//2),'#D39E54',2)
   for z,off,dy in seq:put(z,x+off,y+dy,j,i)
   rows.append([x,y,x+w,y+h])
   if i+1<n:y+=h+a['air'][i]+round(spacing*(i+1)/(n-1))-round(spacing*i/(n-1))
  lines.append(rows)
  require(rows[-1][3]<=bottom)
  edges.append([l,l+a['width']])
 def tabpair():
  # An interlocked pair inside the verse stays completely intact on this plate.
  for j,y in [(0,start),(2,947)]:
   _,x,delta,xs,side,lo,hi=options(k,j)[0]
   f,b=label[j:j+2]
   require(side=='L')
   paints.rounded_rectangle((x-9,y+delta-4,x+width(f)+8,y+delta+ht(f)+3),6,'#FFF9E9',RIM,2)
   put(f,x,y+delta,j,0);put(b,xs,y,j+1,0)
   lines.append([art[-1][1]['dst']]);edges.append([xs,xs+width(b)])
  require(lines[1][0][1]-lines[0][0][3]>=ledger(k)[1]+2)
  rule(paints,83,952,(lines[0][0][3]+lines[1][0][1])//2)
 if k=='w057':
  from discord import discord
  lines,edges=discord(out,k,put,start)
 elif k=='w014':
  tabpair()
 else:
  _,height,w,g,a,b=columns(k);sep=73+w+g//2
  bottom=min(1021,label[3]['b'][3]-2)
  if v=='D':
   frame(paints,57,start-10,979,bottom+9,'#FFFAED')
   paints.line((sep,start-2,sep,bottom+2),GOLD,2)
  else:
   for u,r in [(57,sep-3),(sep+3,979)]:
    frame(paints,u,start-10,r,bottom+9,'#FFFAED' if v=='E' else '#FFFCF3',12 if v=='F' else 8)
  column(a,73,1);column(b,73+w+g,3)
  for j in (0,1):
   t=label[2*j];q=label[2*j+1]
   group=[(z,s) for z,s in art if s['group']==j*2+1]
   seq=[i for z,a in group[1:] for i in a['members']]
   require(sorted(seq)==list(range(len(q['components']))),k,'coverage')
   h=group[0][1];h['group']=2*j
   require(h['text']==t['text'] and group[1][1]['text']==wordcopy(k)[q['role'].upper()+'_VERSE_REF'])
   require(all(r['text']==q['text'] for z,r in group[2:]))
   # Independent order by source line and horizontal position on that line.
   ids=[s['members'] for z,s in group[1:]]
   row=[(int(ht(q)>48 and (z['b'][1]+z['b'][3])/2>(q['b'][1]+q['b'][3])/2),z['b'][0]) for z,s in group[1:]]
   require(row==sorted(row),k,'order')
 for z,s in art:require(spot(im,out,z,s['dst']),k,'core',s['role'])
 return art,lines,edges
def draw_fixed(k,im,pr,out,trim):
 c=wordcopy(k);facts=selected[k]['facts']
 trivia.verify(facts,c['TRIVIA_BULLETS'])
 def allbullets(pic):
  return sorted([(b,len(q)) for b,q in components(pic,(84,1285,107,1440),120) if len(q)>30 and b[0]>=88 and b[2]<=104 and 6<=b[3]-b[1]<=14],key=lambda x:x[0][1])
 pts=allbullets(im)
 require(len(pts)==len(facts)==3 and pts==allbullets(out),k,'three bullets',pts)
 fixed=[]
 for j,(bullet,n) in enumerate(pts):
  a=[109,bullet[1]-9,957,pts[j+1][0][1]-9 if j<2 else 1440]
  m=mask(im.crop(a),105).histogram()[255]
  require(m>700 and pixels(im.crop(a))==pixels(out.crop(a)) and pixels(pr.crop(trimbox(a)))==pixels(trim.crop(trimbox(a))),k,j,'facts')
  fixed.append(dict(bullet=bullet,window=a,wording=facts[j],ink=m,native=pixels(im.crop(a)),trim=pixels(pr.crop(trimbox(a)))))
 for a,b in [((0,0,1024,635),(0,0,750,431)),((0,1033,1024,1536),(0,707,750,1050))]:
  require(pixels(im.crop(a))==pixels(out.crop(a)) and pixels(pr.crop(b))==pixels(trim.crop(b)),k,'outside panel')
 return dict(facts=fixed,script={s:c[s] for s in ('GREEK','HEBREW','GREEK_TRANSLIT','HEBREW_TRANSLIT','OT_REFS','NT_REFS')},
   script_pixels=pixels(out.crop((0,1033,1024,1245))),pips=data['entries'][k]['observation']['counts'])
