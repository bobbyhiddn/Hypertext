"""Use the exact reward lettering on the current Lot, including both numbers."""
from stock import *
def assets(k):
 im,old=original(k);entry=edition[k];obs=data['entries'][k]
 r=entry['rules'];z=obs['observation']['rewards']
 top=[spacer(im,q['box'],115,True) for q in z['first']]
 a,t,b,y=spacer(im,z['second']['box'],115,True)
 cuts=[(l,e) for l,e in obs['ribbon_blanks'] if e-l>=9]
 require(len(cuts)==3,(k,cuts))
 bottom=[[l,t,e,y] for l,e in zip([a]+[v for _,v in cuts],[v for v,_ in cuts]+[b])]
 words=['CHAPTER','VALUE:',str(r['chapter_value']),'POINTS','PORTION','VALUE:',str(r['visitor_letters'])+'/'+str(r['owner_letters']),'LETTERS']
 require(r['chapter_value']==r['points'] and len(top)==len(bottom)==4)
 # No unowned strokes anywhere on the ribbon.
 field=(151,325,875,456)
 unassigned=mask(im.crop(field),115,True)
 for b in top+bottom:unassigned.paste(0,tuple(translate(b,-151,-325)))
 require(not unassigned.getbbox(),k,'reward ink',unassigned.getbbox())
 return words,top+bottom
def folds(im,out,g):
 # Adapt the angled folds only. Extend existing unmarked navy across the text bed.
 grow={15:30,20:48}[g]
 surf=im.copy()
 for x in (141,875):require(im.crop((x,322,x+10,458)).getchannel('R').getextrema()[1]<90)
 strips=[im.crop((x,317,x+10,464)).resize((744,147),Image.Resampling.BICUBIC) for x in (141,875)]
 bed=Image.composite(strips[1],strips[0],Image.linear_gradient('L').rotate(90).resize(strips[0].size))
 alpha=Image.new('L',bed.size);alpha.paste(255,(4,4,740,143))
 surf.paste(bed,(143,317),alpha.filter(ImageFilter.GaussianBlur(2)))
 cuts=[(47,47),(52,52),(124,124-grow),(147,147-grow),(883,883+grow),(906,906+grow),(978,978),(984,984)]
 for (a,l),(b,r) in pairwise(cuts):
  piece=surf.crop((a,273,b,550))
  if b-a!=r-l:piece=piece.resize((r-l,277),Image.Resampling.LANCZOS)
  m=Image.new('L',piece.size,255)
  for i in range(12):
   for y in (i,276-i):m.paste(round(255*i/12),(0,y,r-l,y+1))
  out.paste(piece,(l,273),m)
 return grow
if __name__=='__main__':
 for k in lots:
  try:
   w,b=assets(k);im=original(k)[0];out=im.copy();grow=folds(im,out,20)
   print(k,w[2],w[6],[round(sum(x[2]-x[0] for x in b[i:i+2])*1.2+12,1) for i in [0,2,4,6]],out.crop((96,324,934,457)).getchannel('R').getextrema())
  except Exception as e:print('error',k,e)
def reward(k,g,v,out):
 im,old=original(k)
 words,boxes=assets(k)
 s=1+g/100
 grow=folds(im,out,g)
 pen=ImageDraw.Draw(out)
 ink,plum,rose,sand='#211F33','#292338','#BC886B','#E8C7A6'
 def trim(l,t,r,b,col):
  for i,c in enumerate((ink,ink,rose,sand,col,col)):
   pen.polygon(octagon(l+i,t+i,r-i,b-i,12-i),c)
 rec=[]
 def row(ix,l,r,cy,space=12,center=True):
  widths=[(boxes[i][2]-boxes[i][0])*s for i in ix]
  w=sum(widths)+space*(len(ix)-1)
  require(w<=r-l,(k,v,g,w,r-l))
  x=(l+r-w)/2 if center else l
  y0=min(boxes[i][1] for i in ix);y1=max(boxes[i][3] for i in ix)
  for i,dx in zip(ix,widths):
   y=cy+(boxes[i][1]-(y0+y1)/2)*s;tag=('chapter-' if i<4 else 'portion-')+str(i%4)
   z=text_asset(im,out,boxes[i],x,y,s,True,tag,words[i])
   a,b,c,d=z['dst']
   require(a>=l-1 and c<=r+1 and b>267 and d<467 and d-b>=32*s,(k,v,tag,z['dst']))
   rec.append(z)
   x+=dx+space
 if v=='D':
  # Full width ribbon, aligned optical centers. Never compress type.
  row(range(4),145-grow,885+grow,356,10)
  row(range(4,8),145-grow,885+grow,425,13)
 elif v=='E':
  cut=625 if len(words[2])==2 else 632
  trim(79,302,952,386,ink);trim(79,387,952,476,plum)
  for a,cy in ((0,346),(4,424)):
   row([a,a+1],93,cut-7,cy,12,False)
   row([a+2,a+3],cut+8,938,cy)
   pen.line((cut,cy-30,cut,cy+30),rose,2)
 elif v=='F':
  pen.rectangle((487,285,540,466),ink)
  for j,(l,r) in enumerate(((96,513),(517,934))):
   trim(l,263,r,477,ink if not j else plum)
   pen.line((l+23,393,r-23,393),rose,2)
   gem(pen,(l+r)//2,393,2,sand)
   i=4*j;row([i],l+14,r-14,301);row([i+1],l+14,r-14,360)
   row([i+2,i+3],l+14,r-14,424,17)
 else:raise ValueError(v)
 require([z['text'] for z in rec]==words)
 guard_records(rec)
 require(min(gaps(a['dst'],b['dst']) for i,a in enumerate(rec) for b in rec[:i])>=5,(k,v,'close rewards'))
 return rec
