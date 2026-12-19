"""Print sheets only. The guide fonts below never touch a card."""
from export import keys,styles,edition,root,Path,Image,pixels,read,write,require
from reportlab.pdfgen.canvas import Canvas
from reportlab.pdfbase import pdfmetrics as fm
from reportlab.pdfbase.ttfonts import TTFont
from reportlab.lib.utils import ImageReader
from reportlab.lib.colors import HexColor
from PIL import ImageDraw
import sys
fonts=Path('/home/cap/Code/Hypertext-Game/assets/fonts')
for f,n in [('S','Sans-Regular'),('B','Serif-Bold'),('R','Serif-Regular'),('I','Serif-Italic')]:
    fm.registerFont(TTFont(f,str(fonts/('Liberation'+n+'.ttf'))))
navy='#152840';gold='#885325';paper='#FBF7EE';green='#17584A';rule='#CAB991'
heads=['Original','A   Classic','B   Reading','C   Inline']
word=['Christmas print','Centered ability','Left-aligned text','Heading on line one']
lot=['Christmas print','Centered rewards','One left margin','Reward values lined up']
notes={
 'w003':('Keep the threshold together.','Find “LORE four or more” on each card. The larger text uses the same letters as the original.',
          'At three line crossings, six letters come from clean examples in this card’s own ability.'),
 'w004':('Follow the action through the line breaks.','The last line starts with CONTEXT. The bold word Pages stays with the condition.',
          'The p in up and the h in has come from this ability. The bottom rule now clears the third fact.'),
 'w008':('Check the longest trivia block.','All 454 characters stay at their original size. Each of the three facts takes two lines.',
          'The original repeats “they” at the Genesis line break. All three layouts follow the single occurrence there in the record.'),
 'l002':('Find all five types in order.','The diagram keeps its five pictures and four plus signs. The larger names sit under the same pictures.',
          'A completed Chapter earns 8 points. For a Portion, the visitor earns 1 Letter and the owner earns 2.')}
W,H=792,612
def make(src,dest):
    dest.mkdir()
    for g in [15,20]:
        file=dest/('Hypertext-Panels-'+str(g)+'.pdf')
        c=Canvas(str(file),pagesize=(W,H),invariant=1,initialFontName='R')
        c.setTitle('Hypertext   /   Full card comparison   /   +%d%%'%g)
        c.setAuthor('Hypertext')
        index=[]
        def box(x,y,w,h,color):
            c.setFillColor(HexColor(color));c.rect(x,H-y-h,w,h,fill=1,stroke=0)
        def txt(x,y,t,s=11,f='R',color=navy,right=False,width=740):
            w=fm.stringWidth(t,f,s)
            if right:x-=w
            require(19<x and x+w<773 and w<=width,(x,w,t))
            c.setFillColor(HexColor(color));c.setFont(f,s);c.drawString(x,H-y,t)
        for page,k in enumerate(('l002','w008','w004','w003'),1):
            islot=k[0]=='l'
            box(0,0,W,H,paper);box(0,0,W,7,navy);box(0,7,W,2,'#B58549')
            txt(24,31,'H Y P E R T E X T     /     PRINT COMPARISON',9.4,'S',gold)
            txt(767,31,'FOUR CARDS AT ACTUAL SIZE     /     %02d   OF   04'%page,9,'S',gold,True)
            txt(23,65,edition[k]['label'].title(),29,'B')
            txt(767,63,('Rewards and slot names' if islot else 'Ability heading and text')+'   +%d%%'%g,16,'I',green,True)
            box(24,75,744,.75,rule)
            for j,v in enumerate(['original','A','B','C']):
                x=24+j*188
                stem=k+'-'+(v if j==0 else str(g)+v)
                im=Image.open(src/(stem+'.png')).convert('RGB')
                require(im.size==(750,1050))
                txt(x,95,heads[j],14,'B',navy if not j else green,width=178)
                txt(x,110,(lot if islot else word)[j],9,'S',gold,width=178)
                c.drawImage(ImageReader(im),x,H-120-252,180,252)
                index.append(dict(page=page,stem=stem,sha=pixels(im),trim=[x,120,180,252]))
            title,l1,l2=notes[k]
            box(24,390,744,.75,rule)
            txt(24,418,title,18,'B')
            txt(24,439,l1,12.5)
            txt(24,458,l2,12.5)
            if islot:
                txt(24,486,'The folds at the ends of the ribbon narrow as the text grows. Compare the space around each reward.',11.5,'I',green)
            else:
                txt(24,486,'The artwork, cost and stat circles stay fixed. The verses, language notes and trivia keep their original lettering.',11.5,'I',green)
            box(24,509,744,.75,rule)
            c.setStrokeColor(HexColor(navy));c.setLineWidth(1.4)
            c.line(25,65,169,65)
            for x in [25,97,169]:c.line(x,60,x,70)
            txt(25,570,'2 inches   /   50.8 mm',10,'S')
            txt(767,547,'US Letter landscape   /   Actual size (100%)   /   Check the ruler before comparing',10,'S',navy,True)
            txt(767,569,'Layout proof only. The original is unchanged. Physical reading and box fit remain open.',11.5,'I',gold,True)
            c.showPage()
        c.save()
        write(dest/('index-'+str(g)+'.json'),index)
if __name__=='__main__':
    make(Path(sys.argv[1]),Path(sys.argv[2]))
