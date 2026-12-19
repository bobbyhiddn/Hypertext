from fixed import *
from scan_lots import marks
def xs(k):
 im=get(k,True)
 plus=marks(im,k)
 cy=round(sum(p[1] for p in plus)/len(plus))
 def gaps(box):
  binary=dark(im.crop(box),140)
  return [(a+box[1],b+box[1]) for a,b in spans(binary.getprojection()[1])]
 y=[(a,b) for a,b in gaps((113,cy-50,925,cy+50)) if a<=cy<b]
 if not y:print(k,'no reading',cy);return
 t,b=y[0]
 runs=[(l+113,r+113) for l,r in spans(dark(im.crop((113,t,925,b)),125).getprojection()[0])]
 return cy,t,b,plus,runs
if __name__=='__main__':
 for k in sorted(lots):
  if k not in groupBoxes:
   cy,t,b,plus,runs=xs(k)
   print(k,cy,t,b,' '.join('%d:%d'%(x,w) for x,y,w,h in plus),'width',sum(r-l for l,r in runs))
   if k in ('l019','l027','l028','l023','l004','l009','l029'):print(runs)
