"""Box grammar for the three alternatives. All title and body ink from the same card."""
from mapping import *
from frames import frame,rule,CREAM,LIGHT,RIM
from build import draw
from ink import plot
from functools import cache
spec={
 'w013':{'D':([7,16,24],), 'E':([7,16],[24]),'F':([4,7,11,16],[19,21,24],570,'lead')},
 'w023':{'D':([7,15,25,33],), 'E':([6,13],[22,33]),'F':([3,7,10,13],[17,21,25,29,33],519,'title')}}
def makeblock(k,g,start,ends,l,r,style='',center=False,sp=9.3):
 h,ts,proof=extract(k)
 s=1+g/100
 seq=[ts[i:j] for i,j in pairwise([start]+ends)]
 if style=='title':seq.insert(0,[h])
 if style=='lead':seq[0].insert(0,h)
 lines=[];metrics=[]
 for j,row in enumerate(seq):
  w=[s*(z['b'][2]-z['b'][0]) for z in row]
  spans=[24 if j==i==0 and style=='lead' else sp for i in range(len(row)-1)]
  width=sum(w)+sum(spans)
  require(width<=r-l,k,style,'width',round(width),r-l,[z.get('token') for z in row])
  x=(l+r-width)/2 if center or (not j and style=='title') else l
  pos=[];m={}
  for z,advance in zip(row,[a+b for a,b in zip(w,spans+[0])]):
   y=(z['b'][1]-z['base'])*s
   pos.append((z,x,y))
   dx,dy,tile=plot(z,x,y,s);alpha=tile.getchannel('A')
   for i,v in enumerate(alpha.tobytes()):
    if v<95:continue
    a,b=dx+i%tile.width,dy+i//tile.width
    m.setdefault(a,[]).append(b)
   x+=advance
  metrics.append({a:(min(z),max(z)+1) for a,z in m.items()});lines.append(pos)
 def top(j):return min(a for a,b in metrics[j].values())
 def bot(j):return max(b for a,b in metrics[j].values())
 baselines=[-top(0)]
 for j in range(1,len(seq)):
  required=6 if j==1 and style=='title' else 4
  pitch=max((metrics[j-1][x+i][1]-q[0]+required for x,q in metrics[j].items() for i in range(-4,5) if x+i in metrics[j-1]),default=bot(j-1)-top(j)+required)
  if style=='lead' and j==1:pitch=max(pitch,bot(0)-top(1)+7)
  baselines.append(baselines[-1]+pitch)
 height=baselines[-1]+bot(-1)
 return dict(lines=lines,style=style,bases=baselines,height=height,l=l,r=r)
def blocks(k,g,v):
 layout=spec[k][v]
 if v=='D':return [makeblock(k,g,0,layout[0],76,960,'title',True)]
 if v=='E':return [makeblock(k,g,0,layout[0],83,957,'lead'),makeblock(k,g,layout[0][-1],layout[1],83,957)]
 a,b,x,t=layout
 return [makeblock(k,g,0,a,79,x-14,t),makeblock(k,g,a[-1],b,x+14,957)]
def minimum(k,g,v,bb):
 a=[b['height'] for b in bb]
 if v=='E':return 645+a[0]+16+a[1]
 return (645 if v=='F' else 643)+max(a)
def ability(out,k,g,v,limit):
 bb=blocks(k,g,v)
 end=max(817,min(830,limit))
 y0=minimum(k,g,v,bb);end=max(end,y0)
 require(end<=limit,(k,g,v,'short',y0-limit))
 p=ImageDraw.Draw(out)
 if v=='D':
  frame(p,57,635,979,end+8,LIGHT)
  p.rectangle((65,642,971,677),'#FBE3B3')
  areas=[(643,end)]
 elif v=='E':
  mid=645+bb[0]['height']+8+round((end-y0)*.5)
  frame(p,57,635,979,mid-1,LIGHT);frame(p,57,mid+1,979,end+8,CREAM)
  areas=[(645,mid-8),(mid+8,end)]
 else:
  x=spec[k]['F'][2]
  frame(p,57,635,x-2,end+8,LIGHT);frame(p,x+2,635,979,end+8,CREAM)
  areas=[(645,end)]*2
 records=[];gaps1=[];bounds=[];reading=[]
 for b,(top,stop) in zip(bb,areas):
  pos=[];slack=stop-top-b['height'];n=len(b['lines'])
  require(slack>=0)
  space=min(slack,12*(n-1))
  for j,row in enumerate(b['lines']):
   y=b['bases'][j]+top+(slack-space)//2+round(space*j/max(1,n-1))
   pos.append([(z,x,t+y) for z,x,t in row])
  h,x,y=pos[0][0];w=(h['b'][2]-h['b'][0])*(1+g/100)
  hgt=(h['b'][3]-h['b'][1])*(1+g/100)
  if b['style']=='title':
   for l,r in [(b['l']+3,round(x)-17),(round(x+w)+17,b['r']-3)]:rule(p,l,r,round(y+hgt/2))
  if b['style']=='lead':
   p.rounded_rectangle((round(x)-8,round(y)-4,round(x+w)+8,round(y+hgt)+4),5,'#FADBA2',RIM,width=2)
  log,air,boxes=draw(out,pos,g)
  require(all(z>=4 for z in air) and all(b['l']-1<=l<r<=b['r']+1 and top<=a<t<=stop for l,a,r,t in boxes),air,boxes,top,stop)
  records.extend(log);gaps1.extend(air);bounds.extend(boxes)
  reading.append([' '.join(z['word'] for z in row) for row in log])
 ts=[a for r in records for a in r]
 require([a['index'] for a in ts]==[None,*range(len(ts)-1)])
 require(' '.join(a['word'] for a in ts[1:])==wordcopy(k)['ABILITY_TEXT'])
 return dict(records=records,gaps=gaps1,marks=bounds,reading=reading,contacts=extract(k)[-1],end=end)
if __name__=='__main__':
 for k in spec:
  for g in (15,20):
   for v in 'DEF':
    try:
     bb=blocks(k,g,v);a=minimum(k,g,v,bb);print(k,g,v,a,[z['height'] for z in bb],ability(original(k)[0].copy(),k,g,v,890)['gaps'])
    except ValueError as e:print('hold',k,g,v,e)
