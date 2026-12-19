"""Flow two complete language lists in the same box. All coordinates are integral."""
from right03 import *
def note_columns(k):
 im=v.master(k);A,B,H=language(k,im)
 def compact(column):
  first=column[:3];refs=column[3:]
  # Only neighbouring source runs from the same line can become a row.
  if len(refs)==3:refs=[refs[0],combined(im,refs[1],refs[2])]
  elif len(refs)==4:
   if refs[-1]['b'][1]-refs[0]['b'][1]<6:refs=[combined(im,*refs[:2]),combined(im,*refs[2:])]
   elif refs[2]['b'][1]-refs[0]['b'][1]<6:refs=[refs[0],combined(im,*refs[1:3]),refs[-1]]
   else:refs=[*refs[:2],combined(im,*refs[2:])]
  ok(sum(q['mask'].histogram()[255]for q in first+refs)==sum(q['mask'].histogram()[255]for q in column))
  return first+refs
 a,b=compact([H]+A[2:]),compact(B)
 def grow(col):
  last=None;t=[]
  for i,z in enumerate(col):
   if i==0:y=NOTES
   else:
    source=between(col[i-1]['b'][3],z['b'][1])
    floor=[0,GLYPHS,0,0,0,0,0][i]
    y=max(floor,advance(last,source),last+([0,5,3,5,5,5,5][i]))
   t.append(y);last=y+v.ht(z)
  ok(last<=BOTTOM,k,'column',col[0]['role'],last)
  return t
 def rhythm(col):
  orig=grow(col);free=BOTTOM-orig[-1]-v.ht(col[-1])
  for extra in range(min(free,7*(len(col)-1)),-1,-1):
   t=[y+round(i*extra/(len(col)-1)) for i,y in enumerate(orig)]
   if all(t[i]>=advance(t[i-1]+v.ht(col[i-1]),between(col[i-1]['b'][3],col[i]['b'][1]))for i in range(1,len(col))):return t
  raise ValueError(k,'spare')
 ta,tb=rhythm(a),rhythm(b)
 # A common header baseline. Retain a ten-pixel native separation at every height.
 # A narrow label may line up with its transliteration while a long script borrows the gutter.
 la=[max(LEARN if i==0 else PANE,570-v.width(z)//2) for i,z in enumerate(a)]
 lb=[min(RIGHT-v.width(z),(906 if i==0 else 833)-v.width(z)//2) for i,z in enumerate(b)]
 for i,z in enumerate(a):
  for j,u in enumerate(b):
   if max(ta[i]-tb[j]-v.ht(u),tb[j]-ta[i]-v.ht(z))>=11:continue
   need=10 if not i and not j else 12
   gap=lb[j]-la[i]-v.width(z)
   if gap>=need:continue
   diff=need-gap
   lmin=LEARN if i==0 else PANE
   more=min(RIGHT-v.width(u)-lb[j],max(diff//2,diff-(la[i]-lmin)))
   lb[j]+=more;la[i]-=(diff-more)
   ok(la[i]>=lmin,k,'paired',z['role'],u['role'],la[i],lb[j])
 seq=[]
 for n,(arr,xs,ys)in enumerate([(a,la,ta),(b,lb,tb)]):
  for x,y,z in zip(xs,ys,arr):
   ok(x>=PANE and x+v.width(z)<=RIGHT and y>=NOTES and y+v.ht(z)<=BOTTOM,k,z['role'])
   seq.append((z,x,y,z['role'],4+n))
 return seq
def wrap(k,tokens):
 fields=[]
 for z,x,y,role,group in tokens:
  bb=z['b'];new=c.translate(bb,x-bb[0],y-bb[1]);x0,y0,x1,y1=new
  ok(x0>=PANE and x1<=RIGHT and y0>=TOP and y1<=BOTTOM,k,role,new)
  if group<4:ok(y1<=QB and (y1<=QA or x0>=TURN),k,'verse rail',new)
  else:ok(y0>=NOTES and (y0>=GLYPHS or x0>=LEARN),k,'script rail',new)
  fields.append((z,dict(role=role,group=group,src=bb,dst=new,text=z['text'],count=z['mask'].histogram()[255],mask=c.pixels(z['mask']),scale=1,ids=z.get('ids',[]))))
 c.fit_roles([q for _,q in fields])
 for j,z in enumerate(v.labels(k)):
  ok(sum(b['count']for _,b in fields if b['group']==j)+(542 if k=='w008'and j==1 else 0)==z['mask'].histogram()[255],k,'verse',j)
 return fields
def grid(k):
 layout,rec,meta=playplan(k);qt,lines=quotes(k);notes=note_columns(k)
 from spacing03 import optical
 qt=optical(k,qt,lines)
 if k=='w021':
  # Measured by tune03.py on the original line. Preserve every inter-dot space.
  ok(lines[0]['rows'][3]==[511,769,886,795],k,'line registration')
  qt=[(z,x-1,y+1,tag,g)if tag.startswith('v1.3.')else (z,x,y,tag,g) for z,x,y,tag,g in qt]
  lines[0]['rows'][3]=c.translate(lines[0]['rows'][3],-1,1)
 fields=wrap(k,qt+notes)
 meta.update(axis=AXIS,top=TOP,bottom=BOTTOM,cross=CROSS,tab=TAB,outline=CONTOUR,lines=lines,fixed=None)
 return layout,rec,fields,meta
def testgrid(k):
 from clearance import proof_air
 try:
  a,b,f,g=grid(k)
  errors,report=proof_air(k,g,[z for _,z in f])
  return k,errors,len(report)
 except Exception as e:return k,[str(e)[:190]],traceback.format_exc()[-300:]
if __name__=='__main__':
 with ProcessPoolExecutor(max_workers=4) as pool:r=list(pool.map(testgrid,W))
 write(D/'fit03.json',r)
 err=[(k,e)for k,e,t in r if e];print('pass',90-len(err),'errors',err[:28])
