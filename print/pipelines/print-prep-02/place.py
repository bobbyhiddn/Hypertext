"""Assemble one private proof from original card masks and registered paper."""
from fit import *
from word import bottom_clearance
from integrity import contrast
@cache
def stock():
 a=h.framed();q=h.stock()
 return a,q
def paper(k,im,p):
 out=im.copy()
 s,t=stock()
 out.paste(t,h.zone)
 # The old studies preserve the exact area occupied by the long tails below the last line.
 for z in bands(k,im,1)[0]:
  if z['b'][3]>1231:
   l,a,r,b=z['bb'];box=(l,1233,r,b+1)
   if b>=1233:
    out.paste(t.crop((l-52,345,r-52,345+box[3]-1233)),box)
 if k=='w008':
  bottom_clearance(k,im,out,0)
  for a,b in [(43,86),(953,993)]:out.paste(im.crop((a,1391,b,1429)),(a,1391))
 for box in [(52,635,981,647),(52,647,79,1233),(960,647,981,1233)]:
  out.paste(s.crop(box),box)
 ax,top,bot=p['axis'],p['top'],p['bottom']
 # Rail, repeated from its plain shaft without crossing the old lettering.
 y0=top-9 if p['fixed']==1 else 644
 y1=bot+10 if p['fixed']==3 else 1232
 rail=s.crop((478,682,517,871))
 out.paste(rail.resize((39,y1-y0),Image.Resampling.LANCZOS),(ax-19,y0))
 if p['fixed']!=1:out.paste(s.crop((478,641,517,665)),(ax-19,641))
 return out
def position(k):
 plan=flow(k);im=v.master(k);out=paper(k,im,plan)
 ax,top,bt=plan['axis'],plan['top'],plan['bottom']
 play=plan['play'];pen=ImageDraw.Draw(out);fields=[];lines=[]
 layout=play['layout']
 rec,gaps,marks=c.draw(out.copy(),layout,20)
 safe_breaks(rec)
 ok(min(gaps)>=4 and max(q[2] for q in marks)<=ax-20 and min(q[0] for q in marks)>=80 and marks[-1][3]<=bt)
 c.wing(pen,(playx:=plan['lo']+ax-plan['margin'])//2,(marks[0][1]+marks[0][3])//2,plan['lo']+1,ax-plan['margin']-3,102)
 if play['split']:
  j=play['split'];b=marks[j][3];a=marks[j+1][1]
  ok(a-b>=20,k,'break')
  c.split(pen,plan['lo']+14,ax-35,(a+b)//2)
 def put(f,x,y,tag,group):
  b=f['b'];new=c.translate(b,x-b[0],y-b[1])
  ok(new[0]>=80 and new[2]<=960 and new[1]>=650 and new[3]<=1222,k,tag,new)
  fields.append((f,dict(role=tag,group=group,src=b,dst=new,text=f['text'],count=f['mask'].histogram()[255],mask=c.pixels(f['mask']),scale=1)))
 fixed=plan['fixed'];labels=v.labels(k)
 if fixed:
  a,b=labels[fixed-1:fixed+1]
  lo=650 if fixed==1 else 1222-v.ht(b)-v.ht(a)-v.ledger(k)[2]-2
  for j,z,py in [(fixed-1,a,lo),(fixed,b,lo+v.ht(a)+v.ledger(k)[fixed-1]+2)]:
   put(z,518-v.width(z)//2,py,'entire'+str(j),j)
  y=(top+fields[-1][1]['dst'][3])//2 if fixed==1 else (lo+bt)//2
  c.split(pen,90,944,y)
 left=ax+plan['margin'];right=plan['bound']
 g=plan['learn']
 # Convert spare space to integer gaps, keeping all native line minima.
 spare=plan['spare'];fshare=min(round(spare*.38),len(g['g'])*4)
 vshare=spare-fshare;seq=plan['verses']
 y=top
 for n,(j,section) in enumerate(seq):
  if n:
   c.split(pen,left+14,right-14,y+plan['vg']//2);y+=plan['vg']
  z=section['lines'];air=section['air']
  intro=section['intro']
  extra=round(vshare*(n+1)/len(seq))-round(vshare*n/len(seq))
  ok(len(air)>0 and len(air)==len(z)-1)
  seen=[];bounds=[]
  for m,(width,ht,parts) in enumerate(z):
   dx=left+(right-left-width)//2
   if k=='w021' and j==1 and m==3:dx-=1  # See registration.py. Keep all three dots aligned.
   for i,(f,off,dy) in enumerate(parts):
    group=j-1 if not i and not m else j
    put(f,dx+off,y+dy,f'v{j}.{m}.{i}',group)
    seen.extend(f.get('ids',[]))
   bounds.append([dx,y,dx+width,y+ht])
   y+=ht
   if m<len(air):y+=air[m]+round(extra*(m+1)/len(air))-round(extra*m/len(air))
  ok(sorted(seen+(stone_excess() if k=='w008' and j==1 else []))==list(range(len(labels[j]['cores']))),k,'verse cover')
  lines.append(dict(verse=j,rows=bounds,intro=intro))
 cross=y+plan['sep']//2
 s,t=stock()
 # Use the original horizontal rail, leaving at least five native rows on both sides.
 bar=s.crop((496,911,981,943)).resize((973-ax,20),Image.Resampling.LANCZOS)
 out.paste(bar,(ax,cross-10))
 y+=plan['sep']
 boundary=(left+right)//2
 div=[]
 for j,((a,b),ht) in enumerate(zip(g['rows'],g['h'])):
  wa,wb=[widths(z) if z else 0 for z in (a,b)]
  L,R=left+wa//2,right-(wb+1)//2
  ca=min(L+max(0,((right-left)//2-wa)//2),R-(wb+1)//2-15-(wa+1)//2) if b else L+max(0,((right-left)//2-wa)//2)
  ca=max(ca,L)
  cb=min(R,max(ca+(wa+1)//2+15+wb//2,R-max(0,((right-left)//2-wb)//2)))
  for target,group,cx in [(a,4,ca),(b,5,cb)]:
   ym=y+(ht-sum(v.ht(z) for z in target)-5*(len(target)-1))//2
   for z in target:
    put(z,cx-v.width(z)//2,ym,z['role'],group);ym+=v.ht(z)+5
  if a and b and ca+(wa+1)//2+5<=boundary<=cb-wb//2-5:
   div.append([y-2,y+ht+1])
  y+=ht
  if j<len(g['g']):y+=g['g'][j]+round(fshare*(j+1)/len(g['g']))-round(fshare*j/len(g['g']))
 ok(y==bt,k,y,bt)
 for y0,y1 in div:
  pen.line((boundary,y0,boundary,y1),'#ab7842')
  pen.line((boundary+1,y0,boundary+1,y1),'#f4d699')
 c.fit_roles([r for a,r in fields])
 for j,z in enumerate(labels):
  parts=[r for a,r in fields if r['group']==j]
  ok(sum(q['count'] for q in parts)+(542 if k=='w008' and j==1 else 0)==z['mask'].histogram()[255],k,'entire verse',j)
 brief={key:plan[key] for key in ('axis','top','bottom','fixed','spare','vg','sep')}
 brief.update(full_heading=g['full'],compact_refs=g['compact'],lines=lines,cross=cross,
   breaks=play['ends'],space=play['space'],split=play['split'],gaps=gaps,marks=marks)
 return im,out,layout,rec,fields,brief
