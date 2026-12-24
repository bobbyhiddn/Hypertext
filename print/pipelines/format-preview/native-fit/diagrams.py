"""A geometry test only. A single piece of ink is never divided."""
from native import *
def diagram_plan(k,n):
 im=get(k,True)
 f=1+n/100
 # Slot boundary measured independently of the same-scale 300 dpi raster.
 # Keep the leading plus with the continuing group (three, four, four slots on row one).
 x={'l019':503,'l027':563,'l029':555}[k]
 floor=964 if k=='l027' else 928
 assert im.crop((x-1,730,x+1,floor)).convert('L').getextrema()[0]>=155
 bands=[];src=[];rows=[]
 for j,(a,b) in enumerate(((119,x),(x,919))):
  q=ink(im,[a,732,b,floor],150)
  l,t,r,u=q
  # Move the ink bands as intact strips only for Creation.
  cuts=[]
  if k=='l027' and n==15:
   cuts=[(829,833)]
  if k=='l027' and n==20:
   cuts=[(826,834),(867,870)] if j==0 else [(829,835),(865,870)]
  for start,end in cuts:
   assert im.crop((a,start,b,end)).convert('L').getextrema()[0]>=153
  parts=[[l,y,r,Y] for y,Y in zip([t]+[h for g,h in cuts],[g for g,h in cuts]+[u])]
  src+=parts;rows.append(parts)
 assert all(width(r)*f<=810 for r in src)
 # Measure the existing scripture and context block, including their ornament.
 gaps={'l027':(641,1112),'l029':(652,1106),'l019':(652,1106)}
 start,stop=gaps[k]
 assert im.crop((62,start,954,685)).convert('L').getextrema()[0]>=155
 assert im.crop((65,995,962,stop)).convert('L').getextrema()[0]>=145
 # The gap includes the rules above and below, with the corner flourishes to the sides.
 # Reserve 8 px to each adjacent block, 16+20 for both rules.
 head,base=start+8+16,stop-8-20
 body=sum(height(r) for r in src)*f
 pad=(base-head-body)/3
 y=head+pad
 for blocks in rows:
  for r in blocks:
   bands.append([r,516-width(r)*f/2,y,width(r)*f,height(r)*f])
   y+=height(r)*f
  y+=pad
 assert abs(y-base)<1e-6
 # Count ink once only. Include every bracket, icon, caption, plus, and PAIR brace.
 box=(119,732,919,floor)
 mask=dark(im.crop(box),150)
 check=Image.new('L',mask.size)
 for rect in src:
  i,j,w,h=rect
  check.paste(dark(im.crop(rect),150),(i-box[0],j-box[1]))
 assert ImageChops.difference(mask,check).getbbox() is None
 assert all(X>=100 and X+W<=932 and Y>=head and Y+H<=base for r,X,Y,W,H in bands)
 return dict(placement=bands,space=round(pad,2),split=x,inner=[head,base],reason='missing separator' if k=='l019' else ('vertical' if pad<5.99 else 'geometry'))
def review():
 plans={}
 for k in ['l027','l029','l019']:
  plans[k]={}
  for n in (15,20):
   p=diagram_plan(k,n)
   print(k,n,p['reason'],p['space'],p['placement'])
   plans[k][str(n)]=p
 (D/'diagrams.json').write_text(json.dumps(plans,indent=1))
if __name__=='__main__':review()

