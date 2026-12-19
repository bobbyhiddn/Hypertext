"""Three local Word studies. Reuse the registered lettering and the MIGHTY plate."""
from pathlib import Path
import sys, json
D=Path(__file__).resolve().parent
F=D.parent
sys.path[:0]=[str(F/z) for z in ('mighty-parchment-01','deck-04','deck-05')]
import highlights as h, columns as v
from PIL import Image,ImageDraw,ImageChops,ImageFilter
from itertools import pairwise
c=h.c
ok=c.require
# Word-index breaks, paragraph, body interword spacing, divider between verses, crossbar
spec={
'w004':([4,9,14,19,24,29,34,37,40,43,46],29,10,803,935),
'w065':([4,8,12,14,18,22,25,28,32,36,39,44],8,10,800,930),
'w015':([3,6,9,13,17,20,23,27,30,34,37],13,10,776,954)}
def plate(k):
 im=v.master(k);card=v.wordcopy(k)
 old=c.cropprint(c.print_fit(im))
 ok(c.pixels(old)==c.pixels(c.cropprint(Image.open(v.R/v.edition[k]['print']).convert('RGB'))))
 if k=='w004':
  _,head,tokens,contacts,*_=c.samples(k)
  head=dict(head,base=head['b'][3])
 else:head,tokens,contacts,_=v.compose(k)
 ok(' '.join(t['token'] for t in tokens)==card['ABILITY_TEXT'])
 ends,br,sp,mid,bar=spec[k]
 ok(ends[-1]==len(tokens) and br in ends)
 layout=[c.line([head],275-c.stretch([head],1.2,0)/2,656+1.2*(head['b'][3]-head['b'][1]),0,1.2)]
 pitch=(1203-733-26)/(len(ends)-1)
 for j,(a,b) in enumerate(pairwise([0]+ends)):
  row=tokens[a:b];w=c.stretch(row,1.2,sp)
  print(k,b,round(w,1),' '.join(t['token'] for t in row)) if __name__!='__main__' else None
  layout.append(c.line(row,91,round(733+j*pitch)+(26 if a>=br else 0),sp,1.2))
 s=h.framed()
 stock=h.stock()
 for a,y,b in [(88,954,464),(534,775,950),(534,1086,950)]:
  rect=a,y-11,b,y+12
  s.paste(stock.crop(c.translate(rect,-52,-635)),rect)
 if bar!=927:
  rect=496,910,981,944
  s.paste(s.crop((496,867,981,901)),rect)
  s.paste(h.framed().crop((496,911,981,943)),(496,bar-16))
 bg=im.copy();bg.paste(s.crop(h.zone),h.zone)
 if k=='w004':
  from word import bottom_clearance
  bottom_clearance(k,im,bg,0)
  for a,b in [(43,86),(953,993)]:bg.paste(im.crop((a,1391,b,1429)),(a,1391))
 rec,gaps,marks=c.draw(bg.copy(),layout,20)
 print('clear',k,gaps,marks)
 ok(max(b[2] for b in marks)<=472 and min(gaps)>=5 and marks[-1][3]<1218,'play',marks)
 p=ends.index(br)+1
 draw=ImageDraw.Draw(bg)
 c.split(draw,101,448,(marks[p][3]+marks[p+1][1])//2)
 c.split(draw,546,928,mid)
 runs=[]
 def put(f,x,y,role):
  b=f['b'];new=c.translate(b,x-b[0],y-b[1])
  ok(new[0]>=519 and new[2]<=961 and new[1]>=648 and new[3]<=1221,role,new)
  runs.append((f,dict(role=role,src=b,dst=new,text=f['text'],count=f['mask'].histogram()[255])))
 for j,lo,hi in [(1,650,mid-10),(3,mid+11,bar-16)]:
  a=v.pack(k,j)(426 if k=="w015" and j==1 else 434)
  lines=a['lines'];g=a['air'][:];g[0]=max(9,min(g[0],13))
  free=hi-lo-sum(l[1] for l in lines)-sum(g)
  print(k,j,'verse',lo,hi,free)
  ok(free>=0,k,j,free)
  y=lo
  for m,(w,ht,z) in enumerate(lines):
   for i,(q,x,dy) in enumerate(z):put(q,739-w//2+x,y+dy,f'v{j}.{m}.{i}')
   if m<len(g):y+=ht+g[m]+round(free*(m+1)/len(g))-round(free*m/len(g))
  orig=v.labels(k)[j]
  ok(sorted(i for row in lines for z,x,y in row[2] for i in z.get('ids',[]))==list(range(len(orig['cores']))))
  ok(lines[0][2][1][0]['text']==card[orig['role'].upper()+'_VERSE_REF'])
 return im,old,card,bg,layout,rec,gaps,marks,contacts,runs,put
def study(k):
 im,old,card,bg,layout,rec,gaps,marks,contacts,runs,put=plate(k)
 bar=spec[k][-1]
 top=bar+18
 # Select whole components by natural line gaps. Include every niqqud and Greek accent.
 seam={'w004':(1150,1146),'w065':(1160,1154),'w015':(1151,1143)}[k]
 foot=1197 if k=='w065' else 1186
 bottom=1223 if k=='w065' else 1219
 ys={'w004':(1028,1094,1139,28),'w065':(1017,1092,1134,29),'w015':(1041,1100,1137,29)}[k]
 script,read,ref,step=ys
 pen=ImageDraw.Draw(bg)
 for a,b in [(top,script-4),(read-3,1215)]:
  pen.line((733,a,733,b),'#ab7842');pen.line((734,a,734,b),'#f4d699')
 for i,(l,r,cx,name,prefix) in enumerate([(76,502,620,'HEBREW','OT'),(534,962,846,'GREEK','NT')]):
  def section(role,box,txt,cut,rows):
   cc=list(v.components(im,box,126))
   f=dict(bb=box,cores=[p for b,p in cc],reg=box,text=txt,role=role)
   ids=[[] for _ in rows]
   for n,(b,pts) in enumerate(cc):
    ids[sum(b[0]>=x for x in cut)].append(n)
   ok(all(ids),k,role,cut)
   for j,((x,y,val),ii) in enumerate(zip(rows,ids)):
    a=v.asset(im,f,ii);a['text']=val
    put(a,x-v.width(a)//2,y,role+str(j))
  if not i:
   section('hebrew',(124,1048,463,1087),'HEBREW/ARAMAIC',[287],[(cx,top,'HEBREW/'),(cx,top+37,'ARAMAIC')])
  else:section('greek',(670,1050,822,1085),'GREEK',[],[(cx,top+17,'GREEK')])
  for label,y0,y1,x,y in [(name,1087,seam[i],821 if i and k=='w004' else cx,script),(name+'_TRANSLIT',seam[i],foot,cx,read)]:
   section(label,(l+15,y0,r-14,y1),card[label],[],[(x,y,card[label])])
  box=l,foot,r,bottom
  txt=prefix+' Refs: '+card[prefix+'_REFS']
  cuts=sorted(b[0] for b,p in v.components(im,box,126) if 6<=b[2]-b[0]<=10 and 6<=b[3]-b[1]<=10)
  seq=txt.split(' • ')
  ok(len(cuts)==len(seq)-1,k,txt,cuts)
  section(prefix,box,txt,cuts,[(cx,ref+j*step,('• ' if j else '')+s) for j,s in enumerate(seq)])
 c.fit_roles([f for t,f in runs])
 print(k,[(r['text'],r['dst']) for t,r in runs if not r['role'].startswith('v')])
 return im,old,card,bg,layout,rec,gaps,marks,contacts,runs
def make(k,d):
 im,old,card,bg,layout,rec,gaps,marks,contacts,runs=study(k)
 ink=Image.new('RGBA',im.size);guard=Image.new('L',im.size)
 for a,r in runs:
  sx,sy,*_=r['src'];x,y,*_=r['dst'];u,b,p,q=c.translate(a['bb'],x-sx,y-sy)
  mask=a['raw'].getchannel('A')
  ok(not ImageChops.multiply(guard.crop((u,b,p,q)),mask).getbbox(),r['role'])
  guard.paste(255,(u,b,p,q),mask)
  ink.paste(a['raw'],(u,b),mask)
 parts=[]
 def patch(tag,box,layer):
  x,y,r,b=box;win=(x-9,y-9,r+9,b+9)
  m=layer.crop(win).filter(ImageFilter.MaxFilter(9)).filter(ImageFilter.GaussianBlur(2.9))
  parts.append((tag,box,None,win,m))
 proof=bg.copy();c.draw(proof,layout,20)
 play=ImageChops.difference(proof,bg).getchannel('R').point(lambda a:255 if a>35 else 0)
 for j,box in enumerate(marks):patch('p'+str(j),box,play)
 for a,r in runs:patch(r['role'],r['dst'],guard)
 # At the oblique slash compare only the matching half of the source heading.
 hh=[(a,r) for a,r in runs if r['role'].startswith('hebrew')]
 ok(len(hh)==2)
 ctrl={}
 for i,(a,r) in enumerate(hh):
  other=hh[1-i][0]
  fragment=im.copy()
  fragment.paste((244,220,169),tuple(other['bb']),other['raw'].getchannel('A'))
  ok(v.spot(im,fragment,a,r['src']))
  ctrl[r['role']]=c.cropprint(c.print_fit(fragment))
 levels={name:0 for name,*_ in parts}
 for n in range(10):
  out=h.light(bg,parts,levels)
  c.draw(out,layout,20)
  out.paste(ink,(0,0),guard)
  tr=c.cropprint(c.print_fit(out))
  checks=[c.measure(im,old,out,tr,r) for a,r in runs]
  for z,(a,r) in zip(checks,runs):
   if r['role'] in ctrl:z['missed']=c.measure(im,ctrl[r['role']],out,tr,r)['missed']
  for j,b in enumerate(marks):
   src=rec[0][0]['original'] if not j else (94,692,939,769)
   checks.append(dict(role='p'+str(j),native=[c.strength(z.crop(q)) for z,q in [(im,src),(out,b)]],
    print=[c.strength(z.crop(c.trimbox(q))) for z,q in [(old,src),(tr,b)]],missed=0))
  errs=c.issues(checks)
  if not errs:break
  for tag,(x,y),(u,t),loss in errs:levels[tag]=min(100,levels[tag]+max(5,round(2.5*max(x-y,u-t))))
 print('issues',k,errs)
 ok(not errs,errs)
 for a,r in runs:ok(v.spot(im,out,a,r['dst']),k,r)
 ok(' '.join(t['word'] for line in rec[1:] for t in line)==card['ABILITY_TEXT'])
 ok(len(card['TRIVIA_BULLETS'])==3)
 ok(im.crop((0,0,1024,635))==out.crop((0,0,1024,635)) and im.crop((0,1234,1024,1429))==out.crop((0,1234,1024,1429)))
 ok(im.crop((0,1458,1024,1536))==out.crop((0,1458,1024,1536)) and tr.size==(750,1050))
 p=d/(card['WORD']+'.png')
 tr.save(p,dpi=(300,300))
 ok(Image.open(p).tobytes()==tr.tobytes())
 c.write(d/(k+'.json'),dict(source=v.edition[k],card=card,ability=rec,gaps=gaps,contacts=contacts,fields=[r for a,r in runs],checks=checks,issues=errs,highlights=levels,sha256=c.digest(p),physical=None))
 return tr
if __name__=='__main__':
 import traceback
 d=D/sys.argv[1];d.mkdir(exist_ok=True)
 for k in spec:
  try:make(k,d)
  except Exception:raise
 sheet=Image.new('RGB',(2370,1110),'#122337')
 for i,k in enumerate(spec):
  record=c.read(d/(k+'.json'))
  face=Image.open(d/(record['card']['WORD']+'.png'))
  x=30+i*780
  ImageDraw.Draw(sheet).rectangle((x-2,28,x+751,1081),fill='#B58D56')
  sheet.paste(face,(x,30))
 sheet.save(d/'Wordy.png',dpi=(300,300))
