from pathlib import Path
from reportlab.pdfgen.canvas import Canvas
from reportlab.pdfbase import pdfmetrics as fm
from reportlab.pdfbase.ttfonts import TTFont
from reportlab.lib.colors import HexColor as color
from reportlab.lib.utils import simpleSplit
D=Path(__file__).resolve().parent
fonts=Path('/home/cap/Code/Hypertext-Game/assets/fonts')
for key,font in [('B','Serif-Bold'),('R','Serif-Regular'),('S','Sans-Regular'),('I','Serif-Italic')]:
    fm.registerFont(TTFont(key,str(fonts/('Liberation'+font+'.ttf'))))
p=Canvas(str(D/'Hypertext-Table-Test.pdf'),pagesize=(612,792),invariant=1)
p.setTitle('Hypertext  /  One Chapter at the table')
p.setAuthor('Hypertext')
navy='#192e49'
ink='#1f3043'
green='#135c51'
gold='#855219'
muted='#455e6b'
edge='#8398a0'
wash='#edf4f1'
cream='#faf5e9'
def band(x,y,w,h,c):
    p.setFillColor(color(c))
    p.rect(x,792-y-h,w,h,stroke=0,fill=1)
def line(x,y,end,b=None,c=edge,width=.62):
    p.setStrokeColor(color(c))
    p.setLineWidth(width)
    p.line(x,792-y,end,792-(b if b is not None else y))
def text(x,y,t,f='S',z=11,c=ink,limit=None,right=False):
    width=fm.stringWidth(t,f,z)
    x0=x-width if right else x
    if x0<32 or x0+width>580 or (limit and width>limit):
        raise ValueError((t,x0,width,limit))
    p.setFont(f,z)
    p.setFillColor(color(c))
    p.drawString(x0,792-y,t)
def para(x,y,t,w=520,size=12,step=16,f='R'):
    lines=simpleSplit(t,f,size,w)
    for i,l in enumerate(lines):
        text(x,y+step*i,l,f,size,ink,w)
    return y+step*(len(lines)-1)
def heading(y,n,t):
    band(38,y-14,19,18,green)
    text(44,y-1,str(n),'B',12,'#ffffff')
    text(66,y,t,'B',16,navy)
def header(n,title,eyebrow,foot):
    p.bookmarkPage('s'+str(n))
    p.addOutlineEntry(title,'s'+str(n))
    text(38,41,'H Y P E R T E X T    /    B A B E L    A L P H A','S',9.5,gold)
    text(574,41,eyebrow,'S',9.5,green,right=True)
    line(38,51,574,c=gold,width=1)
    text(38,83,title,'B',26,navy)
    line(38,743,574)
    text(38,759,foot,'S',9,muted)
    text(574,759,str(n)+'   /   2','S',9,green,right=True)
def blank(x,y,w,label):
    text(x,y,label,'S',10,muted)
    line(x+fm.stringWidth(label,'S',10)+6,y+2,x+w)
header(1,'Can the table play one Chapter?','OBSERVER SHEET     /     DURING PLAY','12 December 2026    •    Keep this page with the observer. Turn over after scoring.')
assert para(38,106,'Use the matching cards and folding guide. Let players teach themselves. If they get stuck, record their question before helping. Keep hands private and use seat numbers.',532,12.5)<=124
blank(38,149,114,'Date')
blank(166,149,216,'Card / guide version')
blank(396,149,68,'Seats')
blank(478,149,96,'Minutes')
heading(181,1,'Check one private hand')
assert para(38,202,'Use a spare, actual-size sample before dealing. Each reader finds a long ability, its target, the upper-right cost and the lower line. Note help, squinting or glare. Cover the answers on page 2.',534)<=220
blank(38,246,152,'Seat / card')
blank(204,246,116,'Light')
blank(335,246,239,'Word or mark missed')
heading(277,2,'Watch the turn without coaching')
text(38,298,'Use a tally for each prompt. Mark an unobserved step with a dash.','R',12)
for j,name in enumerate(['Reveal','Activate','Record','End','Redeem','Grace','Score']):
    x=38+j*76.6
    band(x,311,74.5,21,wash)
    text(x+7,325,name,'S',10,green)
    line(x,354,x+74)
text(38,377,'Record one incident per line. Include a clean recovery or a choice the player enjoyed.','R',12)
xs=[38,115,231,425,574]
band(38,388,536,23,navy)
for x,s in zip(xs,['Turn / seat','Card or step','What the player did or asked','Help or recovery']):
    text(x+6,403,s,'S',10,'#ffffff')
for j in range(5):
    line(38,411+30*j,574)
for x in xs:
    line(x,411,x,531)
blank(38,555,247,'Missed offers / eligible offers')
blank(301,555,273,'Repeated short hand / missing type')
blank(38,581,536,'First unassisted turn or sticking point')
heading(612,3,'Listen to each player separately')
assert para(38,634,'What was worth keeping? What felt slow or difficult? Would you choose another Chapter? Note a comeback, a stressful reversal or a moment of discovery in the player’s own words.',534)<=652
line(38,682,574)
line(38,710,574)
text(38,731,'If teaching took time, record it separately. A blank line means unknown.','I',11,muted)
p.showPage()
header(2,'Three decisions to try after play','OBSERVER KEY     /     AFTER SCORING','September 12 recording    •    Times are minutes and seconds. Finding numbers match the review index.')
assert para(38,106,'These are new examples built from the questions players asked. The checks use the Christmas rules. Let players try each decision first. Keep their answers separate from the replay results.',530,12.5)<=124
def case(y,n,title,tag,question,answer,h):
    heading(y,n,title)
    text(574,y-1,tag,'S',9.5,gold,right=True)
    end=para(38,y+22,question,532,12.2)
    top=end+11
    band(38,top,536,h,wash)
    band(38,top,3,h,green)
    bottom=para(51,top+17,answer,510,11.8,15)
    assert bottom<=top+h-6,(title,bottom,top+h)
    print(title,top+h)
    return top+h
need=case(155,1,'Do I need six cards?','54:43  /  56:41     •     F07, F12',
    'Pentateuch is in the middle. You hold BUILD, SETH and KEEPER. You have no Letters. Reveal EARTH. Which two types are missing? Would you keep EARTH or use its ability?',
    'You need a NOUN and an ADJECTIVE. EARTH is a NOUN. In this test, the next card is MIGHTY, an ADJECTIVE. Keeping EARTH and drawing MIGHTY completes all five slots for an 8-point Page. Using EARTH gets one eligible Word and leaves four in hand. The next card is hidden when you decide.',74)
assert need<=283
need=case(310,2,'Can I still use a Word from hand?','01:35  /  55:35     •     F06, F21',
    'You saved one Letter on a previous turn. You pass on HEAR and draw ELDER. Can you use HEAR now? What happens to MIGHTY and STONE, the next two cards in the Tower?',
    'Yes. Finish the pass first. In Activate, spend the saved Letter to use HEAR from hand. Reveal MIGHTY and add it to your hand. Look at STONE and leave it on top. A Letter earned later in Record has to wait for another turn.',59)
assert need<=424
need=case(451,3,'Can the last discard change the lead?','58:18–58:32     •     F10, F26',
    'Three players, no Pages yet. Seat 1 discards its last Word, EARTH, at End. Seat 2 has BUILD, MIGHTY, SETH and KEEPER. Pentateuch is shared. Who can take EARTH, and when do you score?',
    'Seat 2 gets first refusal and accepts. Seat 1 is empty and earns 2. In Grace, seat 2 makes the first Page for 8 plus 2. No second Empty Wreath. Seat 3 also gets a final Record stage. Score after Grace. With no other points, seat 2 has 10 against seat 1’s 2. The debt clears at reset.',74)
assert need<=579
line(38,598,574,c=gold)
text(38,619,'Carry the result into the next edition','B',16,navy)
assert para(38,640,'Keep one result for each test. Record the seat, exact wording or mark, expected action, actual action and any prompt. Change one thing and try the same situation again. Leave it open if it never came up.',533,12)<=658
blank(38,683,175,'Finding / seat')
blank(227,683,347,'What to change or preserve')
blank(38,709,536,'Retest version and result')
text(38,730,'Check the cut border and box closure with the full deck and both folded sheets.','I',11,muted)
p.showPage()
p.save()
