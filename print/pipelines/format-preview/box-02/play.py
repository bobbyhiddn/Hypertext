from frames import *
from ink import phrase
# End indices in canonical order. A new action or a conditional starts
# each E step and each F right column.
splits={
 'w003':([7,15,28,36],[6,15],[28,36],[3,7,11,15],[20,24,28,32,36],518),
 'w004':([14,26,36,46],[9,19,29],[36,46],[4,9,14,22,29],[34,37,40,43,46],568),
 'w008':([1,2,3,4],[1],[2,3,4],[1,2],[3,4,5,6],487)}
@lru_cache(None)
def tokens(k,v):
 if k!='w008':return samples(k)
 im,h,ts,rep,cc,hc=stone()
 if v!='F':return im,h,ts,rep,cc,hc
 lines=['Look at the bottom','three cards of the Tower.','Add one of those cards that is',
        'a NOUN to your hand','and put the other cards','on the bottom of the Tower.']
 pieces=[]
 used=[]
 for i,((l,t,r,b),label) in enumerate(zip([(80,690,309,725),(309,690,605,725),(605,690,960,725),
    (81,726,343,762),(343,726,624,762),(624,726,958,762)],lines)):
  refs=[(z,0,0) for z,((x,y,u,d),pts,col) in enumerate(cc) if l<=x<u<=r and t<=y<d<=b]
  used.extend(z for z,_,_ in refs)
  tile=phrase(cc,refs)
  tile.update({'token':label,'id':i,'base':722 if i<3 else 754})
  pieces.append(tile)
 require(sorted(used)==list(range(len(cc))))
 require(' '.join(lines)==load(k)[3]['ABILITY_TEXT'])
 return im,h,pieces,rep,cc,hc
def play(k,g,v,out):
 im,h,ts,rep,cc,hc=tokens(k,v)
 s=(100+g)/100
 boxmin=635;end=835
 d=ImageDraw.Draw(out)
 full,up,down,left,right,cut=splits[k]
 logs=[];allrows=[];gaps=[];bounds=[]
 def block(start,ends,l,top,r,bottom,kind='',align='left',space=9.4):
  if k=='w008' and bottom==827:bottom=821
  lines=[ts[a:b] for a,b in pairwise([start]+ends)]
  heading=dict(h,base=h['b'][3])
  if kind=='head':lines.insert(0,[heading])
  if kind=='lead':lines[0].insert(0,heading)
  asc=[max(u['base']-u['b'][1] for u in ln)*s for ln in lines]
  des=[max(u['b'][3]-u['base'] for u in ln)*s for ln in lines]
  # The protected gap is measured between actual ink across a four-pixel
  # neighbourhood. Keep every line in both columns optically distinct.
  extents=[a+b for a,b in zip(asc,des)]
  gap=(bottom-top-sum(extents))/max(1,len(lines)-1)
  pos=[];cur=top
  for j,ln in enumerate(lines):
   w=[(u['b'][2]-u['b'][0])*s for u in ln]
   sp=[25 if kind=='lead' and j==i==0 else space for i in range(len(ln)-1)]
   total=sum(w)+sum(sp)
   require(total<=r-l+0.01,k,v,j,round(total,1),'max',r-l,[t.get('token') for t in ln])
   x=(l+r-total)/2 if align=='center' or (j==0 and kind=='head') else l
   baseline=cur+asc[j]
   if k=='w004' and v=='F' and start==0 and j==3:baseline-=0.5
   if len(lines)==1:baseline+=(bottom-top-extents[j])/2
   row=[]
   for t,width,advance in zip(ln,w,sp+[0]):
    row.append((t,x,baseline+(t['b'][1]-t['base'])*s));x+=width+advance
   pos.append(row);cur+=extents[j]+gap
  if kind=='head':
   a=round(pos[0][0][1]);m=round(top+asc[0]/2)
   rule(d,l+4,a-15,m);rule(d,r-(a-l)+15,r-4,m)
  if kind=='lead':
   x=round(pos[0][0][1]);y=round(pos[0][0][2])
   d.rounded_rectangle((x-9,y-4,x+round((h['b'][2]-h['b'][0])*s)+9,y+round(asc[0])+4),5,'#F8D99D',RIM,width=2)
  placed,clear,marks=draw(out,pos,g)
  require(min(clear or [10])>=4,k,v,'ink gap',clear,marks)
  require(all(l-2<=x and x1<=r+2 and top-2<=y and y1<=bottom+2 for x,y,x1,y1 in marks),marks)
  allrows.extend(placed);gaps.extend(clear);bounds.extend(marks)
  logs.append(dict(bounds=[l,top,r,bottom],lines=[' '.join(t['word'] for t in row) for row in placed]))
 if v=='D':
  frame(d,57,boxmin,979,end,LIGHT)
  # The two flanking rules carry the title. Keep the text baseline free.
  for y in range(641,677):
   q=max(0,min(1,(y-663)/13))
   col=tuple(round(a*(1-q)+b*q) for a,b in zip((253,226,178),(255,242,210)))
   d.line((65,y,971,y),col)
  block(0,full,78,642,958,827,'head','center',9.2)
 elif v=='E':
  mid={'w003':733,'w004':753,'w008':704}[k]
  frame(d,57,boxmin,979,mid-1,LIGHT);frame(d,57,mid+1,979,end,CREAM)
  block(0,up,86,645 if k=='w004' else 647,956,mid-8,'lead')
  block(up[-1],down,86,mid+7,956,827)
 else:
  frame(d,57,boxmin,cut-2,end,LIGHT)
  frame(d,cut+2,boxmin,979,end,CREAM)
  block(0,left,80,642 if k=='w003' else 663 if k=='w008' else 646,cut-14,806 if k=='w008' else 827,'lead' if k=='w004' else 'head','left',9.1)
  block(left[-1],right,cut+14,646,958,827,'','left',9.1)
  require(max(a['placed'][2] for ln in allrows[:len(left)] for a in ln)<cut)
 flat=[q for row in allrows for q in row]
 require([q['index'] for q in flat]==[None,*range(len(ts))])
 require(' '.join(q['word'] for q in flat[1:])==load(k)[3]['ABILITY_TEXT'])
 require(all(t['scale']==s for t in flat))
 require(all(e['overlap']>=.87 and e['coverage']>=.87 and min(t['fraction'] for t in e['matches'])>=.8 for e in rep))
 require(len(gaps) and min(gaps)>=4)
 return dict(tiles=allrows,gaps=gaps,lines=bounds,flow=logs,contacts=rep)
if __name__=='__main__':
 for k in keys[:-1]:
  for v in 'DEF':
   for g in [15,20]:
    try:
     z=play(k,g,v,master(k).copy())
     print(k,g,v,z['gaps'])
    except ValueError as e:print('hold',k,g,v,e)
