"""Landscape Letter. All card lettering is embedded as part of the checked RGB trims."""
from stock import *
from proof import Canvas,ImageReader,HexColor,fm
names=['Original','D   Title band','E   Stacked','F   Columns']
sample=['Christmas print','One continuous rule','One step per box','Left, then right']
award=['Christmas print','One ribbon','Values aligned','One award per column']
cards=['w013','w023','l019','l027']
notes={
 'w013':('Which cards in Sheol can you take?',
 'Look for the restriction about a card type in one of your Pages. Compare the full-width lines with the two columns.',
 'The tabs beside the verses free up space above. Check the last line of the third fact near the gold rule.'),
 'w023':('Who chooses the card to reveal?',
 'Find the instruction after the reveal. The two cards from Sheol must match the type of the revealed card.',
 'The p in “player.” and the th in “then” touched. The same letters in “player” and “that” on this card supply them.'),
 'l019':('What separates the two ADJECTIVEs?',
 'The original omitted a plus between slots four and five. The new layouts repeat the first plus from this card.',
 'Count three VERBs, two ADJECTIVEs and one NOUN. A Chapter is worth 10 points. A Portion pays 1 or 2 Letters.'),
 'l027':('Which slots form a pair?',
 'Look for the brace beneath the last two slots. Those two stay blank. The first five slots each call for a different type.',
 'Compare the rewards. A Chapter is worth 14 points. A Portion pays the visitor 2 Letters and the owner 3.')}
def sheet(d,target):
 target.mkdir()
 for g in (15,20):
  path=target/f'Hypertext-Fit-{g}.pdf'
  c=Canvas(str(path),pagesize=(792,612),invariant=1,initialFontName='R')
  c.setTitle(f'Hypertext   /   Text box studies   /   +{g}%')
  c.setAuthor('Hypertext')
  navy='#14283E';gold='#864F23';pine='#215D50';faint='#C9B68E'
  def box(l,t,w,h,col):
   c.setFillColor(HexColor(col));c.rect(l,612-t-h,w,h,stroke=0,fill=1)
  def line(l,t,r,b,w=.8,col=faint):
   c.setStrokeColor(HexColor(col));c.setLineWidth(w);c.line(l,612-t,r,612-b)
  def text(x,t,words,face='R',pt=12,color=navy,maxw=742,rt=False):
   width=fm.stringWidth(words,face,pt)
   if rt:x-=width
   require(x>=20 and x+width<=772 and width<=maxw,(x,width,words))
   c.setFont(face,pt);c.setFillColor(HexColor(color));c.drawString(x,612-t,words)
  images=[]
  for n,k in enumerate(cards,1):
   lot=k.startswith('l')
   folder=home/(('lots' if lot else 'words')+d.name)
   box(0,0,792,612,'#FBF8F0');box(0,0,792,7,navy);box(0,7,792,2,'#B98B47')
   text(24,32,'H Y P E R T E X T     /     READING STUDIES','S',9.4,gold)
   text(768,32,'ACTUAL SIZE     /     %02d   OF   04'%n,'S',9.4,gold,rt=True)
   text(24,66,edition[k]['label'].title(),'B',30)
   text(768,63,('Rewards and slot names' if lot else 'Ability heading and text')+f'   +{g}%','I',16,pine,rt=True)
   line(24,77,768,77)
   for j,name in enumerate(names):
    x=24+188*j
    stem=k+'-'+('original' if j==0 else str(g)+'DEF'[j-1])
    pic=Image.open(folder/(stem+'.png')).convert('RGB')
    require(pic.size==(750,1050))
    if j:require(pixels(pic)==read(folder/(stem+'.json'))['trim'])
    else:require(pixels(pic)==pixels(original(k)[1]))
    images.append(dict(page=n,stem=stem,sha=pixels(pic),trim=[x,126,180,252]))
    text(x,97,name,'B',14,pine if j else navy,maxw=179)
    text(x,113,(award if lot else sample)[j],'S',9.4,gold,maxw=179)
    c.drawImage(ImageReader(pic),x,234,180,252)
   line(24,395,768,395)
   prompt,a,b=notes[k]
   text(24,421,prompt,'B',18)
   text(24,445,a,'R',12.5)
   text(24,465,b,'R',12.5)
   text(24,494,('Read each column from top to bottom in F. Icons and joins keep their size. The verse and context stay in place.' if lot else
            'Read each verse with its reference. The two language panels and all three facts keep their original spacing.'),'I',12,pine)
   line(24,517,768,517)
   line(25,550,169,550,1.4,navy)
   for x in [25,97,169]:line(x,544,x,556,1.4,navy)
   text(25,575,'2 inches   /   50.8 mm','S',10)
   text(768,551,'US Letter landscape   /   Actual size (100%)   /   Check the ruler before comparing','S',10,navy,maxw=570,rt=True)
   text(768,575,'Four sample cards at 2½ × 3½ inches. Reading in hand still needs a paper test.','I',11.5,gold,maxw=570,rt=True)
   c.showPage()
  c.save();write(target/f'index-{g}.json',images)
  print(path,path.stat().st_size,digest(path)[:16])
if __name__=='__main__':sheet(Path(sys.argv[1]),Path(sys.argv[2]))
