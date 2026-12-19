"""Group each verse with its own address. Lock the script, refs and fact rows to the source."""
from frames import *
from phrases import bounds
from word import bottom_clearance
from export import bullets
copy={
'w003':[['Genesis 6:4','— “the same became mighty men','which were of old,','men of renown”'],
         ['Luke 1:49','— “For he that is mighty','hath done to me great things”']],
'w004':[['Genesis 11:9','— “from thence did the LORD','scatter them abroad','upon the face of all the earth”'],
         ['Matthew 26:31','— “the sheep of the flock','shall be scattered abroad”']],
'w008':[['Genesis 11:3','— “And they had brick for','stone, and slime had they','for morter”'],
         ['Matthew 16:18','— “upon this rock','I will build my church”']]}
def bbox(im,w):
 return translate(rect_of(im.crop(w),145),*w[:2])
def put(im,out,rect,x,y,text,tag):
 field=bbox(im,rect);l,t,r,b=field
 raw=im.crop(rect);ox=x-l;oy=y-t
 # A single integral translation per intact run, including its punctuation.
 mask=raw.getchannel('R').point(lambda v:255 if v<145 else 0)
 rim=raw.getchannel('R').point(lambda v:255 if v<205 else 0)
 halo=ImageChops.multiply(mask.filter(ImageFilter.MaxFilter(3)),rim)
 new=translate(rect,ox,oy)
 out.paste(raw,tuple(new[:2]),halo)
 src=Image.new('RGB',raw.size)
 src.paste(raw,(0,0),mask)
 return dict(role=tag,text=text,window=rect,src=field,dst=translate(field,ox,oy),
       cutoff=145,light=False,ink=pixels(src),mask=pixels(mask),count=mask.histogram()[-1])
def lesson(k,v,out,playend):
 im,pr,z,c=load(k)
 protected=[]
 for f in z['fields']:
  if f['role'].startswith(('ot','nt')):continue
  protected.append(dict(f,dst=f['src']))
 # Keep all original language glyphs, references, diacritics and facts.
 # The lower cap moves away from the original descenders in two cases.
 if k in ('w004','w008'):
  bottom_clearance(k,im,out,0)
  # Extend only below the last intact row of both original side rails.
  for l,r in ((43,86),(953,993)):
   out.paste(im.crop((l,1391,r,1429)),(l,1391))
  for x in ((141,341) if k=='w004' else (417,607)):
   require(im.crop((x-3,1429,x+13,1431)).getchannel('R').getextrema()[0]<100)
 checkroles(im,out,protected)
 require(pixels(out.crop((0,1028,1024,1429)))==pixels(im.crop((0,1028,1024,1429))))
 facts,below=check_ink(k,im,out,c,protected)
 pen=ImageDraw.Draw(out)
 learn_frame(pen,v)
 ops=[];clear=[]
 for i,pre in enumerate(['ot','nt']):
  heading=next(a for a in z['fields'] if a['role']==pre+'-heading')
  label=heading['text'];hw=heading['window']
  rs=bounds[k][i]
  txt=copy[k][i]
  require(' '.join(txt)==c[pre.upper()+'_VERSE_LINE'],txt,c[pre.upper()+'_VERSE_LINE'])
  full=[81,826,950,898] if i==0 else [78,961,962,1005]
  actual=im.crop(full).getchannel('R').point(lambda v:255 if v<145 else 0)
  assigned=Image.new('L',im.size)
  for rect in rs:
   m=im.crop(rect).getchannel('R').point(lambda v:255 if v<145 else 0)
   require(ImageChops.multiply(m,assigned.crop(rect)).getbbox() is None,k,'double ink')
   assigned.paste(255,rect,m)
  if k=='w008' and i==0:
   require(rect_of(im.crop((473,864,480,897)),138) is None)
   assigned.paste(255,(406,863,476,898))
  require(not ImageChops.subtract(actual,assigned.crop(full)).getbbox(),k,'missing ink')
  lo,hi=(80,496) if i==0 else (542,958)
  def width(rect):
   a,t,r,b=bbox(im,rect);return r-a
  span=width(hw)+32+width(rs[0])
  x=(lo+hi-span)//2 if v=='D' else lo+4
  top=853
  addr=hi-width(rs[0])-4 if v=='F' else x+width(hw)+32
  head=put(im,out,hw,x,top,label,pre+'-heading')
  ref=put(im,out,rs[0],addr,top,txt[0],pre+'-reference')
  ops.extend([head,ref])
  original=next(a['src'] for a in z['fields'] if a['role'] in (pre,pre+'-1'))
  required=original[1]-heading['src'][3]
  require(addr-head['dst'][2]>=required+2)
  prev=ref;total=0
  ys=([893,932,970] if k=='w003' else [892,929,965] if k=='w004' else [894,932,971]) if i==0 else [902,945]
  for j,(rect,words,y) in enumerate(zip(rs[1:],txt[1:],ys,strict=True)):
   x=(lo+hi-width(rect))//2 if v=='D' else lo+2
   field=put(im,out,rect,x,y,words,pre+'-'+str(j+1))
   a,t,r,b=field['dst']
   require(lo<=a and r<=hi,(k,pre,j,field['dst']))
   need=required if j==0 else (dict(w003=0,w004=7,w008=2)[k] if i==0 else 4)
   prevbot=max(head['dst'][3],ref['dst'][3]) if j==0 else prev['dst'][3]
   require(y-prevbot>=need,(k,pre,j,y,prevbot,need))
   clear.append([field['role'],y-prevbot,need])
   prev=field
   ops.append(field)
  require(prev['dst'][3]<=next(a['src'][3] for a in z['fields'] if a['role']=='nt'))
 require(853-playend>={'w003':22,'w004':23,'w008':32}[k])
 lastot=max(e['dst'][2] for e in ops if e['role'].startswith('ot'))
 firstnt=min(e['dst'][0] for e in ops if e['role'].startswith('nt'))
 require(firstnt-lastot>=dict(w003=38,w004=27,w008=33)[k],'parallel gutters')
 clear.append(['parallel',firstnt-lastot,dict(w003=38,w004=27,w008=33)[k]])
 checkroles(im,out,ops+protected);fit_roles(ops+protected)
 return dict(fields=ops+protected,three_facts=facts,below_trivia=below,spacing=clear)
