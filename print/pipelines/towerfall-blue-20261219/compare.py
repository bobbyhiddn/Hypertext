from box import *
from proof import upright
def comparison():
 sheet=I.new('RGB',(2350,1970),'#f3ebd9')
 ink(sheet,1175,67,'HYPERTEXT     /     TOWERFALL',42,'b',shade[0],8)
 for x,txt in zip([312,889,1462,2033],['ORIGINAL BACK','PACKAGING','TAROT FOLIO','FOLDED REVERSE']):
  ink(sheet,x,155,txt,27,'s','#734820',4)
 for n,kind in enumerate(['Learn','Table']):
  f=upright(str(n+1)+'-'+kind+'-Face.png',False)
  art=turn(I.open(P/'Box-Top.png').crop((894,906,2706,2094)),270) if not n else I.open(P/'Insert-Outside.png').crop((1336,1628,2189,3091))
  q=[trim(n),art,f.crop((38,38,863,1463)),f.crop((2513,38,3338,1463))]
  for j,(a,x,t) in enumerate(zip(q,[312,889,1462,2033],(['Word','Small Stout lid','First Chapter','Your turn'] if not n else ['Lot','Word back · insert','At the Table','Scoring']))):
   a.thumbnail((535,740),lan)
   y=565+n*887
   l=x-a.width//2;v=y-a.height//2
   mask=I.new('L',sheet.size);mask.paste(84,(l+3,v+11,l+3+a.width,v+11+a.height))
   sheet.paste('#241c12',(0,0,*sheet.size),mask.filter(ImageFilter.GaussianBlur(9)))
   sheet.paste(a,(l,v))
   ink(sheet,x,y+431,t,40,'b',shade[n])
 d=ImageDraw.Draw(sheet);d.line((57,1040,2293,1040),fill='#c59952',width=3)
 sheet.save(D/'Proofs/Hypertext-Comparison.jpg',quality=95,subsampling=0)
 sheet.resize((1551,1300),lan).save(C/'review-comp.jpg',quality=92,subsampling=0)
if __name__=='__main__':comparison()
