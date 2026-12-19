"""Create the four US Letter pages for a family game. Coordinates run from the top."""
from pathlib import Path
from reportlab.pdfgen.canvas import Canvas
from reportlab.lib.colors import HexColor
from reportlab.pdfbase import pdfmetrics
from reportlab.pdfbase.ttfonts import TTFont
from math import sin, cos, pi
import re
D=Path(__file__).resolve().parent
fonts=Path('/home/cap/Code/Hypertext-Game/assets/fonts')
for name,file in [('Serif','Serif-Regular'),('Title','Serif-Bold'),('Body','Sans-Regular'),('Italic','Serif-Italic')]:
    pdfmetrics.registerFont(TTFont(name,str(fonts/f'Liberation{file}.ttf')))
navy='#192845'; gold='#996522'; green='#186054'; pen='#243246'; white='#ffffff'
quiet='#49596b'; soft='#e9f3ef'; sand='#f7f1e6'; line='#bec9ce'; burg='#8c3743'
bold='Helvetica-Bold'
c=Canvas(str(D.parent/'Hypertext-Table.pdf'),pagesize=(612,792),pageCompression=1,invariant=1)
c.setTitle('Hypertext  /  Babel Alpha  /  Christmas table guide')
c.setAuthor('Hypertext')
def width(s,f,z):return pdfmetrics.stringWidth(s,f,z)
def box(x,y,w,h,col,edge=None,r=0):
    c.setFillColor(HexColor(col))
    if edge:c.setStrokeColor(HexColor(edge))
    c.setLineWidth(.65)
    c.roundRect(x,792-y-h,w,h,r,stroke=int(bool(edge)),fill=1)
def rule(x,y,x2,y2,col=line,lw=.65):
    c.setStrokeColor(HexColor(col))
    c.setLineWidth(lw)
    c.line(x,792-y,x2,792-y2)
def txt(x,y,s,f='Body',z=11,col=pen,a='left',maxw=None):
    s=str(s)
    if maxw: assert width(s,f,z)<=maxw+.1,(s,width(s,f,z),maxw)
    c.setFillColor(HexColor(col))
    c.setFont(f,z)
    {'left':c.drawString,'center':c.drawCentredString,'right':c.drawRightString}[a](x,792-y,s)
def para(x,y,w,s,z=11.2,lh=14.3,f='Body',col=pen,limit=756):
    lines=[]
    for part in s.split('\n'):
        row=''
        for word in part.split():
            if width((row+' '+word).strip(),f,z)>w and row:
                lines.append(row)
                row=''
            row=(row+' '+word).strip()
        lines.append(row)
    for row in lines:
        assert y<=limit+.1,(row,y,limit)
        txt(x,y,row,f,z,col,maxw=w)
        y+=lh
    return y
def star(x,y,r,col):
    c.setFillColor(HexColor(col))
    p=c.beginPath()
    for k in range(16):
        a=pi*k/8
        d=r if k%4==0 else (r*.6 if k%2==0 else r*.24)
        (p.lineTo if k else p.moveTo)(x+cos(a)*d,792-y+sin(a)*d)
    p.close()
    c.drawPath(p,stroke=0,fill=1)
def header(i,title,tag):
    c.bookmarkPage(str(i))
    c.addOutlineEntry(title,str(i))
    star(49,42,12,gold)
    txt(68,45,'H Y P E R T E X T',bold,10,navy)
    txt(573,45,'BABEL ALPHA     /     CHRISTMAS 2026',bold,8.8,green,'right')
    rule(39,56,573,56,navy,1.1)
    txt(39,94,title,'Title',33,navy,maxw=400)
    txt(573,90,tag,bold,9,gold,'right',131)
    rule(39,741,573,741)
    txt(39,757,'HYPERTEXT     /     FAMILY PLAYTEST     •     12 DEC 2026',bold,8,quiet)
    txt(573,757,f'TABLE GUIDE      {i}  /  4',bold,8,quiet,'right')
def head(x,y,t):txt(x,y,t,'Title',17,navy)
def step(n,y,title,s,h):
    box(39,y,28,28,green,r=5)
    txt(53,y+20,n,'Title',18,white,'center')
    head(78,y+16,title)
    para(78,y+36,491,s,11.4,14.7,limit=y+h)
def bar(y,cols,rows,h=24):
    for i,row in enumerate(rows):
        x=39
        box(x,y,sum(cols),h,navy if not i else (soft if i%2 else '#f6f8f9'))
        for j,(v,w) in enumerate(zip(row,cols)):
            txt(x+9 if j==0 else x+w/2,y+h*.5+3.6,v,bold if (i==0 or j==0) else 'Body',
                9.6 if i==0 else 11,white if not i else pen,'center' if j else 'left',w-13)
            x+=w
        y+=h
header(1,'Your first Chapter','2–6 PLAYERS')
box(39,112,534,66,soft,r=6)
txt(52,134,'Make a Page by matching the Lot in the middle.','Title',16,green)
para(52,152,505,'A Lot is a recipe for a set of Words. Pages score points. Anyone can match any player’s Portion Lot to earn Letters. Play three Chapters for a Quick game. Highest total wins.',11.3,14.2,limit=170)
head(39,206,'Set the table')
para(39,225,532,'Shuffle the 90 Words into a face-down Tower. Turn its top card face up to start Sheol, the discard pile. Deal seven Words to each player. Keep hands private. Leave space for cards in Resolve.',11.4,15,limit=256)
para(39,275,532,'Shuffle the 30 Lots separately. Turn up one shared Chapter Lot in the center. Deal each player one face-up Portion Lot. Start with zero Letters and no Wreaths. Pick a starting player and go clockwise.',11.4,15,limit=306)
rule(39,319,573,319)
step(1,335,'Reveal one Word from the Tower','Activate it now by discarding its printed cost from hand. Spend zero Letters and draw no extra card. Or pass, keep the Word and draw one more card from the Tower without activating either card.',76)
step(2,416,'Activate from your hand if you want','Pay one Letter and the printed cost in other hand cards. Repeat while you can pay. For any activation, put the Word and its payment cards in Resolve. Follow the ability in order, then move them to Sheol. Cards in Resolve are out of reach until then.',84)
step(3,510,'Record every set you choose','Show a complete match from your hand. Put each shared match face up in front of you as a Page. Send each Portion match to Sheol and take Letters. Each Portion pays you once per Chapter. You can keep making Pages. Save new Letters for later turns.',83)
step(4,602,'End with a discard','If you have a card left, discard one to Sheol. With three or more players, offer that discard for Redeem. If your hand is now empty, close the Chapter with Grace. Otherwise the next player takes a turn.',83)
box(39,694,534,34,sand,r=5)
txt(51,715,'PRINTED COST',bold,9,gold)
txt(158,715,'Common  0      /      Uncommon  0      /      Rare  1      /      Glorious  2',bold,10.6,navy)
c.showPage()
header(2,'Matches & scoring','KEEP ON THE TABLE')
head(39,126,'Read the two lines on a Lot')
bar(139,[104,134,146,150],[['MATCH','PAGE POINTS','VISITOR LETTERS','OWNER LETTERS'],['5 cards','8','1','2'],['6 cards','10','1','2'],['7 cards','14','2','3']],22)
para(39,247,533,'Use the points for the shared Chapter Lot. For a Portion, read the split left to right. You get the first number for someone else’s Lot and the second for yours. A trade or replacement resets that Portion for everyone.',11.1,14.7,limit=279)
para(39,301,533,'Only one TITLE per match may stand in for a NOUN or NAME. Declare the swap. A TITLE in a TITLE slot uses no swap. For example, Pentateuch takes one of each type. Two TITLEs can cover its TITLE and its missing NAME.',11.1,14.7,limit=332)
def short(y,label,body,limit):
    txt(39,y,label,bold,10.3,green,maxw=94)
    para(139,y,432,body,11.15,14.2,limit=limit)
short(356,'REDEEM','With 3+ players, offer only the normal End discard, starting at the next seat clockwise. First to accept takes it and owes a discard before their next Reveal. Once per player per Chapter. No one can take a debt discard.',401)
short(421,'GRACE','Take the Record Wreath for the first Page. The closer takes the Empty Wreath. Each other player gets one last Record stage, clockwise. Repeat the Chapter Lot freely. Used Portions stay used. No other stages or extra Empty Wreath.',465)
box(39,482,534,109,soft,r=6)
txt(51,504,'Page points  +  3 per saved Letter  +  2 per Wreath  −  held costs','Title',15.5,green,maxw=510)
para(51,524,510,'Count Pages you still have. Both Wreaths can go to one player. Subtract 1 for each Common or Uncommon still in hand, 2 for each Rare and 3 for each Glorious. Negative totals count.',11.1,14.2,limit=555)
txt(51,577,'Example     8 for one Page   +   6 for two Letters   +   2 for one Wreath   −   2 for a Rare   =   14',bold,10,navy,maxw=508)
short(614,'RESET','Add scores once. Set aside the used Chapter Lot. Return all Portions to the Lot deck. Gather all 90 Words, including Pages and waiting cards. Clear counters and debts. Shuffle, set up again and rotate the starter clockwise.',657)
short(680,'TIE FOR FIRST','After the last Chapter, only tied leaders play again. Shuffle the Words, seed Sheol and deal seven each. Reveal a fresh Chapter Lot with no Portions. Play until the first shared match wins immediately. Skip scoring.',726)
c.showPage()

header(3,'Keep score','QUICK  /  3 CHAPTERS')
para(39,121,534,'Write points in the first four scoring columns. Enter held costs as a positive number to subtract. Add each Chapter to the previous running total. Use a second sheet for six Chapters or four sheets for twelve.',10.6,13,limit=150)
for k in range(3):
    y=172+185*k
    txt(39,y,f'Chapter {k+1}','Title',16,navy)
    txt(164,y,'Shared Lot',bold,9,green)
    rule(219,y+1,388,y+1,quiet)
    txt(404,y,'Starter',bold,9,green)
    rule(443,y+1,573,y+1,quiet)
    y+=10
    widths=[119,55,74,76,62,73,75]
    assert sum(widths)==534
    box(39,y,534,20,navy)
    x=39
    for lab,w in zip(['PLAYER','PAGES','LETTERS × 3','WREATHS × 2','− HELD','CHAPTER','RUNNING'],widths):
        txt(x+w/2,y+13.5,lab,bold,8.3,white,'center',w-5)
        x+=w
    y+=20
    for j in range(6):
        box(39,y+j*20,534,20,'#f5f7f8' if j%2 else white)
        box(498,y+j*20,75,20,soft)
        txt(44,y+j*20+13.5,j+1,'Body',8.4,quiet)
    x=39
    for w in widths+[0]:
        rule(x,y,x,y+120)
        x+=w
    for j in range(7):rule(39,y+j*20,573,y+j*20)
txt(39,722,'Winner','Title',14,green)
rule(95,723,389,723,quiet)
txt(407,722,'Points','Title',14,green)
rule(457,723,573,723,quiet)
c.showPage()

header(4,'Counters & reminders','CUT ALONG THE LINES')
para(39,120,532,'Give each player one numbered strip and a pencil. Track Letters as a balance. Mark the seats whose Portions you’ve used. Clear a seat for everyone if its Lot changes. Erase all marks after each Chapter.',10.8,14,limit=150)
for k in range(6):
    y=161+k*68
    box(39,y,534,68,white,line)
    box(40,y+1,62,66,soft)
    txt(71,y+21,'SEAT',bold,8,green,'center')
    txt(71,y+50,k+1,'Title',26,navy,'center')
    txt(115,y+18,'LETTERS',bold,8,green)
    rule(115,y+50,208,y+50,quiet)
    txt(227,y+18,'PORTIONS USED',bold,8,green)
    for j in range(6):
        box(227+j*26,y+30,20,20,white,quiet,r=2)
        txt(237+j*26,y+44,j+1,'Body',10,quiet,'center')
    txt(405,y+18,'REDEEM  /  3+ PLAYERS',bold,8,green)
    for j,name in enumerate(['Used','Owe 1']):
        box(405+j*73,y+32,15,15,white,quiet,r=2)
        txt(426+j*73,y+44,name,'Body',10.2,pen)
for i,(title,reason,color) in enumerate([('Record Wreath','First shared Page',green),('Empty Wreath','Closed the Chapter',burg)]):
    x=39+i*267
    box(x,569,267,61,sand,line)
    star(x+24,599,15,color)
    txt(x+48,595,title,'Title',15,navy)
    txt(x+48,613,reason,'Body',10.5,pen)
    txt(x+243,606,'+2','Title',22,color,'right')
head(39,659,'A few tricky moments')
para(39,680,532,'Check “Used” and “Owe 1” together when you Redeem. Clear only “Owe 1” after paying. If the Tower runs out, shuffle Sheol into a new Tower. Keep cards in Resolve and any open Redeem discard aside. Draw as many as you can. Card text can make exceptions.',11.1,14.7,limit=726)
c.showPage()
c.save()
