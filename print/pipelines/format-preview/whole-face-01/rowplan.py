"""Geometric test of one-line Lot recipes in native px. No rendering or overlays."""
from lineslots import *
from ribbon_check import study
from itertools import pairwise
import math
def slot_fit(k,n,im):
 cy,t,b,pl,runs=xs(k)
 f=1+n/100
 count=lots[k]['cards']
 bw=dark(im.crop((113,t,925,b)),125)
 marks_=[]
 for x,y,w,h in pl:
  a,r=next(pair for pair in runs if pair[0]<=x<pair[1])
  assert r-a==w,(k,r-a,w)
  marks_.append([a,r])
 if k=='l019':
  assert len(pl)==4 and im.crop((642,740,646,911)).convert('L').getextrema()[0]>=155
  marks_.insert(3,[642,646])
 assert len(marks_)==count-1
 segments=list(zip([113]+[r for l,r in marks_],[l for l,r in marks_]+[925]))
 labels=[];widths=[];edges=[]
 for j,(l,r) in enumerate(segments):
  z=dark(im.crop((l,t,r,b)),125).getbbox()
  if k=='l027' and j>=5:
   assert z is None
   labels.append(None);widths.append(80);edges.append(0);continue
  assert z is not None
  a,u,c,v=z
  labels.append([l+a,u+t,l+c,v+t])
  widths.append(math.ceil((c-a)*f))
  edges.append(min(a,r-l-c))
 assert all(not any(l<=x+113<r for l,r in marks_) or any(l<=x+113<r for l,r in marks_ if not (l==642 and k=='l019'))
            for x,q in enumerate(bw.getprojection()[0]) if q)
 assert min(e for e in edges if e)>0
 top_end=dark(im.crop((110,730,923,t)),135).getbbox()[3]+730
 low_start=dark(im.crop((110,b,923,918)),135).getbbox()[1]+b
 vh=math.ceil((b-t)*f)
 vertical=(low_start-top_end-vh)/2
 # Measure each original bracket width, including Creation's wider last slot.
 rails=dark(im.crop((95,885,942,906)),132).getprojection()[0]
 brackets=[(a+95,b+95) for a,b in spans(rails) if b-a>=35]
 assert len(brackets)==count
 boxes=[b-a for a,b in brackets]
 original=[(a+b)/2 for a,b in brackets]
 # Preserve the exact sign sizes and allow one extra pixel for the missing one.
 signs=[16 if k=='l019' and j==3 else r-l for j,(l,r) in enumerate(marks_)]
 maxspan=836
 def schedule(pad,delta):
  starts=[max((a+b)/2-delta,99+max(box,width)/2) for (a,b),box,width in zip(brackets,boxes,widths)]
  limits=[min((a+b)/2+delta,935-max(box,width)/2) for (a,b),box,width in zip(brackets,boxes,widths)]
  distance=[max((boxes[j]+boxes[j+1])/2+5,(widths[j]+widths[j+1])/2+sign+2*pad) for j,sign in enumerate(signs)]
  for i,h in enumerate(distance):starts[i+1]=max(starts[i+1],starts[i]+h)
  for i in reversed(range(count-1)):limits[i]=min(limits[i],limits[i+1]-distance[i])
  if any(l>r for l,r in zip(starts,limits)):return None
  pts=[]
  for j,x in enumerate(original):
   l=starts[j] if not j else max(starts[j],pts[-1]+distance[j-1])
   pts.append(min(limits[j],max(l,x)))
  return pts
 for pad in (8,7,6,5):
  for delta in range(0,80):
   centers=schedule(pad,delta)
   if centers:break
  if centers:break
 if not centers:print('no solution',k,n);return dict(fits=False,width=None,vertical=vertical,min_gap=0)
 size=centers[-1]-centers[0]+(max(widths[0],boxes[0])+max(widths[-1],boxes[-1]))/2
 assert all(centers[j+1]-centers[j]>=(boxes[j]+boxes[j+1])/2+5 for j in range(count-1))
 operators=[((a+widths[j]/2)+(b-widths[j+1]/2))/2 for j,(a,b) in enumerate(pairwise(centers))]
 gaps=[min(operators[j]-signs[j]/2-a-widths[j]/2,b-widths[j+1]/2-operators[j]-signs[j]/2)
       for j,(a,b) in enumerate(pairwise(centers))]
 assert min(gaps)>=pad-1e-6
 return dict(width=size,span=maxspan,margin=min(centers[0]-max(widths[0],boxes[0])/2-99,935-centers[-1]-max(widths[-1],boxes[-1])/2),original=original,boxes=boxes,offset=delta,centers=centers,source_labels=labels,
             source_operators=marks_,widths=widths,sign_x=operators,sign_width=signs,
             min_gap=min(gaps),vertical=vertical,row_height=vh,inner_y=[top_end,low_start],
             brace=k=='l027',missing=k=='l019',fits=size<=maxspan and vertical>=4)
def fold(k,n):
 im=get(k);r=study(k,n)
 # Locate the actual inner contour on both ends. The stripe has light pixels on both
 # sides of its dark tip. The inner edge next to the front face is the reference.
 bounds=[]
 for y in range(247,316):
  mask=[im.getpixel((x,y))[0]<140 for x in range(750)]
  legs=[(l,r) for l,r in spans(mask) if 60<=l<111 and 5<=r-l<=13]
  backs=[(l,r) for l,r in spans(mask) if 643<r<=696 and 5<=r-l<=13]
  if not legs or not backs:continue
  l,R=legs[0];L,b=backs[-1]
  a=next((x for x in range(R,120) if mask[x]),None)
  c=next((x for x in range(L-1,634,-1) if mask[x]),None)
  if a is not None and c is not None:bounds.append((a,c+1))
 assert len(bounds)>=50,(k,len(bounds))
 # Outer span 624 at 300ppi, x=65.5..689.5. Reserve 3px for each gold front rail.
 left=max(a for a,b in bounds);right=min(b for a,b in bounds)
 room=min(377.5-r['inner_span']/2-3-left,right-377.5-r['inner_span']/2-3)
 # Measure a shallower V inside the existing outline retaining 11px stroke zone
 # and 6px navy between the two gold edges. No shrinking of letters.
 maxnotch=r['tail']-3-11-6
 return dict(inner=r['inner_span'],side=r['side'],tails=r['tail'],apex=[left,right],
             old_notch_clearance=room,notch_limit=maxnotch,old_notch_usable=room>=6)
def run():
 allrows={}
 for k in sorted(lots):
  im=get(k,True)
  for n in (15,20):
   chart=slot_fit(k,n,im) if k not in groupBoxes else None
   ribbon=fold(k,n)
   allrows.setdefault(k,{})[str(n)]=dict(row=chart,ribbon=ribbon)
   if chart:print(k,n,chart['width'],chart['vertical'],chart['min_gap'],chart['fits'])
 for n in ['15','20']:
  a=[z[n]['ribbon'] for z in allrows.values()]
  print(n,Counter(z['old_notch_clearance'] for z in a),min(z['side'] for z in a),min(z['notch_limit'] for z in a))
 (parent/'lots.json').write_text(json.dumps(allrows,indent=1))
if __name__=='__main__':run()
