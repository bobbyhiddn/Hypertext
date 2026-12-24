"""Landscape Letter. All card lettering is embedded as part of the checked RGB trims."""
from base import *
from proof import Canvas,ImageReader,HexColor,fm
names=['Original','D   Title band','E   Stacked','F   Columns']
sample=['Christmas print','One continuous rule','One step per box','Left, then right']
award=['Christmas print','One ribbon','Values aligned','One award per column']
cards=['w004','w003','w008','l002']
notes={
 'w004':('When do you draw another card?',
 'Follow the action through “to your hand”. Then find the condition about Pages and the CONTEXT total.',
 'Compare the references under the Greek word. The gold rule below the third fact now clears the letters.'),
 'w003':('Which cards can you take from Sheol?',
 'Find “LORE four or more”. In E the second instruction begins in a new box. In F it starts at the top right.',
 'Check the Hebrew marks, the transliteration and the three references below. They keep their original spacing.'),
 'w008':('What can you keep, and where do the other cards go?',
 'Read the three facts. This is the longest trivia section in the deck, with 454 characters across six lines.',
 'The original repeats “they” at the line break in Genesis. D, E and F follow the single occurrence in the card record.'),
 'l002':('What does a Portion earn each player?',
 'Compare the two numbers on the ribbon. The visitor earns 1 Letter and the owner earns 2. A Chapter is worth 8 points.',
 'Count the five types and four plus signs. Compare the verse and the five lines of context below the diagram.')}
def sheet(d,target):
 target.mkdir()
 for g in (15,20):
  path=target/f'Hypertext-Boxes-{g}.pdf'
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
   lot=k=='l002'
   box(0,0,792,612,'#FBF8F0');box(0,0,792,7,navy);box(0,7,792,2,'#B98B47')
   text(24,32,'H Y P E R T E X T     /     TEXT BOX STUDIES','S',9.4,gold)
   text(768,32,'ACTUAL SIZE     /     %02d   OF   04'%n,'S',9.4,gold,rt=True)
   text(24,66,edition[k]['label'].title(),'B',30)
   text(768,63,('Rewards and slot names' if lot else 'Ability heading and text')+f'   +{g}%','I',16,pine,rt=True)
   line(24,77,768,77)
   for j,name in enumerate(names):
    x=24+188*j
    stem=k+'-'+('original' if j==0 else str(g)+'DEF'[j-1])
    pic=Image.open(d/(stem+'.png')).convert('RGB')
    require(pic.size==(750,1050))
    if j:require(pixels(pic)==read(d/(stem+'.json'))['trim'])
    else:require(pixels(pic)==pixels(load(k)[1]))
    images.append(dict(page=n,stem=stem,sha=pixels(pic),trim=[x,126,180,252]))
    text(x,97,name,'B',14,pine if j else navy,maxw=179)
    text(x,113,(award if lot else sample)[j],'S',9.4,gold,maxw=179)
    c.drawImage(ImageReader(pic),x,234,180,252)
   line(24,395,768,395)
   prompt,a,b=notes[k]
   text(24,421,prompt,'B',18)
   text(24,445,a,'R',12.5)
   text(24,465,b,'R',12.5)
   text(24,494,('Read each column from top to bottom in F. The icons, joins and context keep their original size.' if lot else
            'Read each verse with its reference, then follow the column down to the language notes.'),'I',12,pine)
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
