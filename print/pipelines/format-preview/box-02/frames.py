"""Panel chrome only. All words and symbols come from the existing edition."""
from base import *
INK='#674327';GOLD='#BE893E';PALE='#F3CF88';LIGHT='#FFF2D2';CREAM='#FFEAC2';RIM='#855529'
def octagon(l,t,r,b,c=9):
 return [(l+c,t),(r-c,t),(r,t+c),(r,b-c),(r-c,b),(l+c,b),(l,b-c),(l,t+c),(l+c,t)]
def gem(p,x,y,r=4,fill=GOLD):
 p.polygon([(x-r,y),(x,y-r),(x+r,y),(x,y+r)],fill)
def rule(p,a,b,y):
 if a>=b:return
 p.line((a,y,b,y),RIM,2)
 for x in (a,b):gem(p,x,y,4,RIM)
def frame(p,l,t,r,b,col,cut=8):
 for i,v in enumerate((INK,INK,PALE,GOLD,col)):
  p.polygon(octagon(l+i,t+i,r-i,b-i,max(3,cut-i//2)),v)
def substrate(im,out,t,b,l=52,r=981):
 # Restrict the transition to the interior of the existing gold frame.
 # The clear parchment between the original horizontal bands is sampled
 # from the same card. It carries no strokes or scenery.
 swatch=im.crop((157,661,410,682))
 require(swatch.getchannel('R').getextrema()[0]>=165)
 mat=swatch.resize((r-l,b-t),Image.Resampling.BICUBIC)
 out.paste(mat,(l,t))
def learn_frame(p,v):
 if v=='D':
  frame(p,57,838,979,1024,LIGHT)
  p.rectangle((63,843,973,885),'#FFF6DD')
  p.line((63,886,973,886),GOLD,2)
  p.line((518,844,518,1018),GOLD,2)
 elif v=='E':
  for l,r in [(57,516),(520,979)]:
   frame(p,l,838,r,1024,LIGHT if l<100 else CREAM)
   rule(p,l+18,r-18,887)
 else:
  for l,r in [(57,516),(520,979)]:
   frame(p,l,838,r,1025,LIGHT,14)
   p.line((l+12,887,r-12,887),GOLD,2)
   gem(p,(l+r)//2,887,4,RIM)
