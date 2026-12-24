"""A short index and all 223 downloaded previews, grouped by physical part."""
from review_pdf import *
def index(r,price,proofs):
 D=r.D
 link=lambda k:D[k]['editor_path']
 r.start('One family copy','Private game on The Game Crafter     /     Blue edition     /     Saved image review','PRINT REVIEW')
 r.txt(34,638,'223',28,serif)
 r.txt(34,620,'images checked',10,bold,muted)
 r.txt(218,638,str(proofs),28,serif)
 r.txt(218,620,'print placements to proof',10,bold,muted)
 r.txt(414,638,price,28,serif)
 r.txt(414,620,'before shipping and tax',10,bold,muted)
 r.rule(601)
 r.txt(34,578,'OPEN IN THE EDITOR',9,bold,gold)
 r.txt(206,578,'SAVED CONTENTS',9,bold,gold)
 r.txt(578,578,'PREVIEWS',9,bold,gold,'right')
 for j,(key,name,note,pg) in enumerate([
  ('W-back','Words','90 faces and a blue back in the Babel deck','2-4'),
  ('L-back','Lots','30 original faces and a green back','5'),
  ('H01-face','Hebrew Letters','22 coins with their own backs, H01 to H22','6'),
  ('G01-face','Greek Letters','24 coins with their own backs, G01 to G24','7'),
  ('Learn-face','Tarot Folio Set','First Chapter and At the Table, both sides','8'),
  ('Box-top','Small Stout Box','One box with a blue lid and base','9'),
  ('Insert-outside','Small Stout Tarot Insert','One blue tray inside the box','9'),
  ('Rings-face','Bullseye','One punchout for two wreaths and an arrow','9')]):
  y=552-26*j
  r.link(34,y,name,link(key),11,165)
  r.txt(206,y,note,10.5,maxw=293)
  r.txt(578,y,pg,10,bold,muted,'right')
 r.txt(34,344,'Both sets show as Untitled Medium Circle Chit Set. Use the separate links above.',10,sans,muted)
 r.txt(34,327,'The four filled sets also show a proof for the set back. Each repeats a back from one of its members.',10,sans,muted)
 r.rule(317)
 r.txt(34,299,'Before you order',19,serif)
 r.link(34,274,'1   Review the proofs', 'https://help.thegamecrafter.com/article/689-how-to-proof-your-images',11)
 r.txt(34,256,'Check the Lot headings, CARD COUNT and bottom labels first. They extend outside the blue safety line.',10)
 r.txt(34,241,'A shifted cut could clip them. Approve only if the full printer proof and that risk are acceptable to you.',10)
 old=Path('poker-before.txt').read_text().splitlines()[0]
 r.link(34,216,'2   Check the old Poker Folio Set',old,11)
 r.txt(34,198,'The printer flags the back of this empty set. Both guides are in the Tarot set. If the warning persists,',10)
 r.txt(34,183,'ask printer support how to clear it. Keep the game private.',10)
 r.link(34,158,'3   Check packing and postage','https://help.thegamecrafter.com/article/43-will-these-parts-fit-into-this-box',11)
 r.txt(34,140,'The editor suggests Medium Pro. Unpunched boards exceed the tray opening. Overflow can travel beside',10)
 r.txt(34,125,'the game box and raise postage. Test the fit with loose pieces after punching.',10)
 r.link(34,100,'4   Confirm one copy and the full cost','https://help.thegamecrafter.com/article/429-how-to-order-your-game',11)
 r.txt(34,82,'After proofing, check shipping, any extra charges, tax and the delivery estimate before you pay.',10)
 r.txt(34,67,'The estimated ship date covers production only. Delivery takes additional time.',10)
 r.end()

def cards(r,a,start):
 back=a+'-back'
 end=start+29
 title='Words' if a=='W' else 'Lots'
 sub='Check every footer. The series line on FLOOD sits close to the safety line. Confirm the blue back.' if a=='W' else 'Inspect the headings, CARD COUNT and lower labels on every Lot. A shifted cut could clip them.'
 r.start('%s   /   %03d - %03d'%(title,start,end),sub,'POKER DECK',r.D[back]['editor_path'])
 for j in range(30):
  x=34+(j%6)*91
  y=567-(j//6)*106
  k=a+'%03d'%(start+j)
  r.pic(k,x,y,85,92)
  r.txt(x+42.5,y-9,k,8,bold,muted,'center')
 if start==1:
  r.pic(back,34,57,53,63)
  r.txt(100,94,'Shared '+('Word' if a=='W' else 'Lot')+' back',12,bold)
  r.txt(100,74,'One of each card. All Cards is selected and each uses the back from its own deck.',9,sans,muted)
 else:
  r.txt(34,78,'The shared Word back appears on page 2. Every face uses that back.',10,sans,muted)
 r.end()
def letters(r,a):
 codes=alphabet(a)
 info={v[0]:v[2] for v in ledger.rows('Letters.csv')}
 hint='Compare Kaf, Mem, Nun, Pe and Tsadi with their final forms.' if a=='H' else 'Match capitals to lowercase letters. Check both forms of Sigma on the same reverse.'
 r.start(titles[a],hint,'%d COINS    /    FACE + BACK'%len(codes),known()[a])
 for j,k in enumerate(codes):
  x=34+(j%4)*138
  y=580-(j//4)*87
  for m,side in enumerate(['face','back']):
   key=k+'-'+side
   need(r.D[key]['editor_path']==known()[a],'group')
   r.pic(key,x+3+62*m,y,59,59)
  r.txt(x+63,y-13,k+'   '+info[k],9,bold,navy,'center',130)
 r.rule(110)
 r.txt(34,85,'Face on the left, back on the right. The square images include the bleed around each round cut.',10,sans,muted)
 r.end()
def folios(r):
 r.start('Two folded guides','The saved backs are already rotated 180 degrees. Check each fold and the page sequence from 01 to 08.',
 'TAROT FOLIOS',r.D['Learn-face']['editor_path'])
 for j,(code,name) in enumerate([('Learn','First Chapter'),('Table','At the Table')]):
  y=640-294*j
  r.txt(34,y,name,15,serif)
  for m,side in enumerate(['face','back']):
   r.pic(code+'-'+side,138,y-126-124*m,435,119)
   r.txt(34,y-70-124*m,side.capitalize(),10,bold,muted)
  if j==0:r.rule(366)
 r.txt(34,73,'Keep the supplied orientation. Read panels 01 to 04, then flip like a book for 05 to 08.',10,sans,muted)
 r.end()
def wraps(r):
 r.start('Blue box, tray and wreaths','The sideways lettering on the flat box wraps reads upright on the finished cover.',
 'PACKAGING + BULLSEYE')
 for j,(k,name) in enumerate([('Box-top','Lid'),('Box-bottom','Base')]):
  x=34+279*j
  r.pic(k,x,415,260,217)
  r.link(x,645,'Small Stout Box   /   '+name,r.D[k]['editor_path'],11)
 r.rule(392)
 r.link(34,365,'Tarot insert   /   Outside',r.D['Insert-outside']['editor_path'],11)
 r.pic('Insert-outside',34,98,211,252)
 r.link(308,365,'Bullseye   /   Face and back',r.D['Rings-face']['editor_path'],11)
 for j,side in enumerate(('face','back')):
  r.pic('Rings-'+side,308+j*100,147,84,195)
 r.txt(308,121,'Check both rims and the center arrow.',10,sans,muted)
 r.txt(308,105,'Both sides use the same upright image.',10,sans,muted)
 r.txt(34,73,'Check the box corners, folds, tray slits and ribbon clearance under the gold emblem before approval.',10,sans,muted)
 r.end()

def produce(price,proofs):
 D=kit()
 need(all(v['status'] in OK for v in D.values()),'unverified image')
 need(sum(r['proof'] in ('Needs to be proofed.','needs proof') for r in D.values())==proofs,'proof count')
 name=Path('Hypertext-Saved-Artwork.pdf')
 tmp=Path('review-build.pdf')
 r=PrintReview(D,tmp)
 index(r,price,proofs)
 for j in (1,31,61):cards(r,'W',j)
 cards(r,'L',1)
 for a in ('H','G'):letters(r,a)
 folios(r)
 wraps(r)
 r.finish()
 tmp.replace(name)
 print(name, name.stat().st_size, 'bytes',len(set(r.shown)), 'fields',r.page,'pages')

