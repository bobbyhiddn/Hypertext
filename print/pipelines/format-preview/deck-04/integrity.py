"""Recheck source pixels in both resolutions. A shared pixel belongs to each overlapping source rectangle only if it contains that ink."""
from placement import *
def mapped(z,f,s):
 image=Image.new('L',(1024,1536))
 image.paste(z['mask'],tuple(f[s][:2]))
 return image.resize((689,1034),Image.Resampling.LANCZOS)
def contrast(k,im,pr,out,trim,art):
 audit=[]
 for ix,(z,f) in enumerate(art):
  row=measure(im,pr,out,trim,f)
  if row['missed']:
   a=trimbox(f['src']);b=trimbox(f['dst'])
   r=pr.getchannel('R').crop(a)
   old=r.point(lambda c:255 if c<102 else 0)
   near=trim.getchannel('R').crop((b[0]-2,b[1]-2,b[0]+r.width+2,b[1]+r.height+2))
   seen=near.filter(ImageFilter.MinFilter(5)).crop((2,2,r.width+2,r.height+2)).point(lambda v:255 if v<142 else 0)
   misses=ImageChops.subtract(old,seen)
   members=[(i,asset0,part) for i,(asset0,part) in enumerate(art) if part['group']==f['group']]
   own=[(i,mapped(asset0,part,'src'),part) for i,asset0,part in members]
   transfers=[]
   for ii,v in enumerate(misses.tobytes()):
    if not v:continue
    x=a[0]+ii%r.width;y=a[1]+ii//r.width
    levels=sorted([(m.getpixel((x-31,y-8)),i,part) for i,m,part in own],reverse=True)
    weight,i,part=levels[0];mine=next(w for w,j,o in levels if j==ix)
    require(weight>130 and i!=ix and mine<60,k,'unresolved print',ix,x,y,weight,mine)
    src=trimbox(part['src']);dst=trimbox(part['dst'])
    xx=x+dst[0]-src[0];yy=y+dst[1]-src[1]
    require(trim.crop((xx-2,yy-2,xx+3,yy+3)).getchannel('R').getextrema()[0]<142,k,'lost neighbour')
    transfers.append([x,y,i,weight,mine,xx,yy])
   require(len(transfers)==row['missed'])
   row.update(shared=transfers,unassigned_before=row['missed'],missed=0)
  audit.append(row)
 return audit
def check_geometry(k,z,lines,art):
 fields=[a for t,a in art];s=labels(k)
 measured=[]
 for j in range(4):
  parts=[(f,t) for f,t in art if t['group']==j]
  require(parts and sorted(p for f,t in parts for p in t['members'])==list(range(len(s[j]['components']))),k,'lower coverage',j)
  require(sum(t['count'] for f,t in parts)==s[j]['mask'].histogram()[255],k,'core count')
 for res,fn in [('native',list),('print',trimbox)]:
  b=[fn(f['b']) for f in s]
  need=[b[0][1]-fn(data['entries'][k]['observation']['body']['box'])[3],*[u[1]-u0[3] for u0,u in pairwise(b)]]
  end=max(fn(p)[3] for p in z['marks'])
  ink=[[fn(f['dst']) for f in fields if f['group']==j] for j in range(4)]
  play=min(a[1] for g in ink for a in g)-end
  distance=[play]
  for j in (0,1,2):
   if j==1:air=min(gaps(a,p) for g in ink[:2] for a in g for h in ink[2:] for p in h)
   elif k=='w014':
    # The label sits next to ink inside a nonrectangular two-line quote.
    head=ink[j][0];f=next(q for q in fields if q['group']==j+1)
    stencil=Image.new('L',(1024,1536))
    stencil.paste(s[j+1]['mask'],tuple(f['dst'][:2]))
    x,y,r,d=head
    if res=='print':
     stencil=stencil.resize((689,1034),Image.Resampling.LANCZOS).point(lambda v:255 if v>=90 else 0)
     x-=31;r-=31;y-=8;d-=8
    air=next((n-1 for n in range(61) if stencil.crop((x-n,y-n,r+n,d+n)).getbbox()),60)
   else:air=min(gaps(a,p) for a in ink[j] for p in ink[j+1])
   distance.append(air)
  require(all(g>=n for g,n in zip(distance,need)),k,res,'role gap',need,distance)
  observed=[]
  for j,boxlist in enumerate(lines):
   ln=[fn(a) for a in boxlist]
   air=[a[1]-p[3] for p,a in pairwise(ln)]
   if k not in ('w057','w014'):
    v=columns(k)[4+j]
    # The reading order is header + address, then the full quotation.
    old=labels(k)[2*j+1]
    if ht(old)>48:
     mid=old['b'][1]+ht(old)/2
     up,down=[getbb([a for a in old['components'] if ((a[1]+a[3])/2<mid)==flag]) for flag in (True,False)]
     clear=fn(down)[1]-fn(up)[3]
     require(all(g>=clear for g in air[v['intro']:]),k,res,'inner gap',air,clear)
    require(all(a>=need[2*j+1] for a in air[:v['intro']]),k,res,'citation gap')
   require(min(air or [3])>=2,k,'line gap')
   observed.append(air)
  measured.append(dict(scale=res,required=need,placed=distance,rows=observed))
 return measured
def safe_breaks(rec):
 # Keep a threshold, a comparison and a counted limit together.
 t=[q['word'] for row in rec for q in row][1:]
 text0=' '.join(t).split();n=0
 for j,r in enumerate(rec[:-1]):
  n+=sum(len(q['word'].split()) for q in r if q['index'] is not None)
  if n:
   require(text0[n]!='or' and text0[n-1] not in ('COMPLEXITY','LORE','CONTEXT','or','up') and text0[n-2:n]!=['up','to'],'count split',text0[n-2:n+2])
