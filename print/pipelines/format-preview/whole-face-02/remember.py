from envelope import *
from reserves import reserve_extra
from itertools import product
def best(n):
 k='w013'
 im,d,p=regions(k)
 parts=pieces_for(d,p,6)
 assert len(parts)==len(content(k).split())==24
 cap,take,extra=reserve_extra(k,im)
 f=1+n/100;head=topbox(im);h=height(head)
 @cache
 def seg(i,j,gap):
  out=[];width=0;upper={};lower={}
  for idx,(row,l,t,r,b,bl,q) in enumerate(parts[i:j]):
   if idx:width+=gap
   out.append((row,l,t,r,b,bl,width))
   for a,y in q:
    x=a-l+width
    upper[x]=min(upper.get(x,999),y-bl)
    lower[x]=max(lower.get(x,-999),y-bl+1)
   width+=r-l
  return width,upper,lower,out
 @cache
 def step(i,j,l,g,h):return pitch(seg(i,j,g),seg(j,l,h),f,4)
 choices=[]
 for a,b in combinations(range(4,22),2):
  ranges=[(0,a),(a,b),(b,24)]
  if b-a<4:continue
  spaces=[[v for v in range(6,11) if 350<=seg(i,j,v)[0]*f<=878] for i,j in ranges]
  for q in product(*spaces):
   if max(q)-min(q)>2:continue
   x,y,z=q
   arr=[seg(i,j,g) for (i,j),g in zip(ranges,q)]
   widths=[round(item[0]*f,3) for item in arr]
   d1=step(0,a,b,x,y);d2=step(a,b,24,y,z)
   advances=[max(d1,d2-2),max(d2,d1-2)]
   up=-min(arr[0][1].values());down=max(arr[-1][2].values())
   H=round((h+up+down)*f+sum(advances)+11,4)
   need=math.ceil(H-115)
   loss=sum((v-sum(widths)/3)**2 for v in widths)+sum((v-8)**2*2400 for v in q)
   if a in (8,9,11,12,14,15) or b in (14,15,17,19,21,22):loss+=80000
   choices.append(((max(0,need-cap),loss,need),[need,ranges,arr,advances,up,H,widths,q]))
 score,(need,lines,arr,advances,up,H,widths,gap)=min(choices,key=lambda p:p[0])
 assert len(choices)>1
 z=dict(id=k,n=n,need=need,space=cap,lines=lines,air=4,step=advances,
  first_up=up,heading=head,computed_height=H,widths=widths,spacing=gap,
  choices=len(choices),minimum=min(o[1][0] for o in choices))
 if cap<need:return z
 cuts=take(need)
 a=654-sum(e-i for _,i,e,col in cuts if e<654)
 b=a+115+need
 title=a+3+(b-a-H)/2
 base=title+f*(h+up)+5
 dest=[];baselines=[]
 for j,(w,_,_,items) in enumerate(arr):
  baselines.append(base)
  for row,l,t,r,B,bl,off in items:
   dest.append([j,row,l,t,r,B,518-f*w/2+f*off,base+f*(t-bl)])
  if j!=2:base+=advances[j]
 z.update(area=[a,b],heading_y=title,dest=dest,cuts=cuts,baseline=baselines)
 result,_=validate(k,n,z)
 return dict(z,verified=result)
if __name__=='__main__':
 for n in [15,20]:
  z=best(n)
  print(n,{k:v for k,v in z.items() if k not in ('dest','cuts')})
