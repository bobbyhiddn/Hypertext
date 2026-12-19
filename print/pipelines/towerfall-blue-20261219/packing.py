from proof import *
from piececheck import rows,crop,cutcoin,Q
from box import turn
def cardarea(c,k,x,y):
 # Actual inside with an even border of bleed trimmed off.
 a=I.open(K/inv[k]['PNG file']).convert('RGB')
 place(c,a,(x,y,198,270))
 mask=I.open(D/'ref/pokerdeck.png').convert('RGBA')
 a.paste(mask,(0,0),mask)
 place(c,a,(x+222,y,198,270))
def headers(c,code,title,sub):
 label(c,38,565,'HYPERTEXT    /    TOWERFALL      •      '+code,11,'Label','l',gold)
 label(c,971,565,'PRIVATE PROOF     /     LEGAL LANDSCAPE     /     100%',10,'Label','r',teal)
 label(c,38,529,title,25,'Head')
 label(c,38,505,sub,12)
 line(c,38,491,970,491,gold,.8)
def coordinates(i):
 if i<2:
  return [(i*18+j,.4375+(j%6)*.775,.56+(j//6)*.815,.75) for j in range(18)]
 return [(36+j,.46+(j%3)*.8,.56+(j//3)*.815,.75) for j in range(9)]+[(45,2.86,.56,.75),(-1,2.86,1.375,.75),(-2,2.86,2.19,.5),(-3,3.99,1.375,1.)]
def diagram(c,col,ox,oy,factor):
 a=coordinates(col)
 w=342*factor;h=198*factor
 c.setFillColor(HexColor('#ece6d8'));c.rect(ox,oy,w,h,fill=1,stroke=0)
 for idx,(q,x,y,dia) in enumerate(a):
  assert min(x,4.75-x,y,2.75-y)>dia/2
  assert all(math.hypot(u-x,v-y)>(dia+d2)/2 for b,u,v,d2 in a[idx+1:])
  art=cutcoin(q,0) if q>=0 else crop({-1:1,-2:0,-3:2}[q])
  fill=I.new('RGB',art.size,'#ece6d8');fill.paste(art,(0,0),art)
  side=72*dia*factor
  place(c,fill,(ox+x*factor*72-side/2,oy+y*factor*72-side/2,side,side))
def create_pack():
 c=pdf('Proofs/Hypertext-Packing.pdf','Packing and proof checks  |  Hypertext',(1008,612))
 headers(c,'01    /    PACKAGING','Blue Word artwork on all three surfaces','Fold-to-fold views at print scale. The decorated box wraps and insert each have their own full-bleed upload.')
 for i,(x,name,w,h,txt) in enumerate([(185,'Top',1188,1812,'Lid'),(513,'Bottom',1120,1726,'Base'),(834,'Outside',853,1463,'Blue tarot insert')]):
  a=I.open(C/(name+'.png'));assert a.size==(w,h)
  place(c,a,(x-w*.12,259-h*.12,w*.24,h*.24))
  label(c,x,22,txt,13,'Head','c')
 ruler(c,760,57)
 c.showPage()
 headers(c,'02    /    ORDER','The tray is narrower than the punchouts','The Game Crafter ships the tokens in small boards. Keep those flat outside the fitted tray until you punch out the pieces.')
 for j,(h,t) in enumerate([('ONE GAME','90 Word cards, 30 Lot cards and two Tarot Folios.'),('ONE BOX','Small Stout Box and the printed Tarot Insert.'),('FIVE SMALL BOARDS','Four for 46 Letter coins. One for both rings and the starter.'),('AT CHECKOUT','Check the packing estimate and delivery window. Allow for extra shipping.')]):
  label(c,44,444-j*80,h,12,'Label','l',gold);label(c,44,417-j*80,t,13,'Head')
 # The difference between the outer board footprint and the tray opening is visible at scale.
 for w,h,col in [(378,234,'#a57e49'),(342,198,'#143f37')]:
  c.setFillColor(HexColor(col));c.rect(764-w/2,319-h/2,w,h,stroke=0,fill=1)
 label(c,764,335,'Inside the tray',19,'Head','c','#fff3d4')
 label(c,764,303,'4¾ × 2¾ inches',15,'Label','c','#ffffff')
 label(c,764,168,'Each unpunched board is 5¼ × 3¼ inches.',13,'Head','c',gold)
 label(c,44,92,'The difference is ½ inch in each direction. An unpunched stack also adds about 0.335 inch above its support.',12)
 label(c,44,66,'Check the printer’s final quote. Keep the punchouts separate in transit if the box would be overfilled.',12)
 c.showPage()
 headers(c,'03    /    AFTER PUNCHING','Pack in three layers','Diagram to scale within each tray. Spread the pieces flat to keep the lid level. The two rings can lie apart.')
 for j,title in enumerate(['18 coins','18 more coins','10 coins, both rings and starter']):
  x=37+j*318;diagram(c,j,x,281,.87)
  label(c,x+148,255,title,14,'Head','c',teal)
 for j,t in enumerate(['Lay the ribbon under the stack. Place the unsleeved cards flat, then one folded guide as a shelf.',
  'Arrange the three layers above. Lay the second folded guide over the pieces. Leave the ribbon end accessible.',
  'Estimated depth is 1.56 inches for the cards, 0.048 for the guides and 0.201 for the pieces. Total 1.809 inches in a 2-inch well.',
  'Both folded guides match the opening exactly on paper. Allow for stock, ribbon, folds, wrappers and shifting pieces.',
  'Test the actual stack and lift it with the ribbon. If the lid rises or a corner binds, take the pieces out and store them separately.']):
  label(c,44,200-31*j,t,12,'Head' if j in (0,2) else 'Label')
 c.showPage()
 headers(c,'04    /    REGISTRATION','Keep the original Lots under review','Full-size files and printer overlays. Red marks the cut and bleed. Keep important details within the dotted blue line.')
 cardarea(c,'l007',49,152);cardarea(c,'w090',537,152)
 label(c,259,440,'Lot 07  /  Parable',15,'Head','c')
 label(c,747,440,'Word 90  /  Flood',15,'Head','c')
 label(c,49,106,'The original Lot headers and series line cross the safety limit. A shifted cut could clip them or leave uneven borders.',13,'Head')
 label(c,49,80,'Inspect all 30 Lots, Word footers and both backs in the actual printer proof. Hold the order if the risk is unacceptable.',12)
 ruler(c,49,49)
 c.showPage();c.save()
if __name__=='__main__':create_pack()
