"""Build the supplementary table aids from the unchanged Christmas edition.
Run from the Christmas worktree with system python3. US Letter, points from top.
"""
from pathlib import Path
from io import BytesIO
from hashlib import sha256
import json, math
from PIL import Image
from reportlab.pdfgen.canvas import Canvas
from reportlab.pdfbase import pdfmetrics as fm
from reportlab.pdfbase.ttfonts import TTFont
from reportlab.lib.colors import HexColor
from reportlab.lib.utils import ImageReader
from reportlab import rl_config
T=Path(__file__).resolve().parent
D=T.parents[1]
F=Path('/home/cap/Code/Hypertext-Game/assets/fonts')
for tag,file in [('Title','Serif-Bold'),('Body','Sans-Regular'),('Quote','Serif-Italic')]:
    fm.registerFont(TTFont(tag,str(F/('Liberation'+file+'.ttf'))))
bold='Helvetica-Bold'
navy='#192845'
ink='#243246'
teal='#155B50'
red='#8C3743'
gold='#875414'
muted='#49596B'
sand='#F7F1E6'
sea='#E9F3EF'
gray='#F1F4F7'
rule='#B6C5CB'
rl_config.useA85=0
def canvas(which,title):
    global c
    c=Canvas(str(T/('Hypertext-'+which+'.pdf')),pagesize=(612,792),pageCompression=1,invariant=1)
    c.setTitle('Hypertext  /  '+title)
    c.setAuthor('Hypertext')
    c.setSubject('Babel Alpha   •   Christmas 2026')
def box(x,y,w,h,color,rad=7,stroke=None):
    c.setLineWidth(.7)
    if stroke:c.setStrokeColor(HexColor(stroke))
    c.setFillColor(HexColor(color))
    c.roundRect(x,792-y-h,w,h,rad,stroke=bool(stroke),fill=1)
def line(x,y,u,v,col=rule,weight=.6):
    c.setStrokeColor(HexColor(col));c.setLineWidth(weight);c.line(x,792-y,u,792-v)
def w(s,f,z):return fm.stringWidth(s,f,z)
def t(x,y,s,z=13,f='Body',col=ink,l=540,align='left'):
    size=w(s,f,z)
    if align=='center': x-=size/2
    if align=='right': x-=size
    assert size<=l+.1 and x>=33 and x+size<=579 and 30<=y<=763,(round(size),s,l)
    assert all(fm.getFont(f).face.charWidths.get(ord(ch)) for ch in s) if f!=bold else s.isascii(),s
    c.setFont(f,z);c.setFillColor(HexColor(col));c.drawString(x,792-y,s)
def para(x,y,s,l=540,z=13.2,lead=17.2,maxlines=3,col=ink,f='Body'):
    rows=[];a=''
    for word in s.split():
        b=(a+' '+word).strip()
        if w(b,f,z)>l:rows.append(a);a=word
        else:a=b
    rows.append(a)
    assert len(rows)<=maxlines,(len(rows),rows)
    for i,s in enumerate(rows):t(x,y+i*lead,s,z,f,col,l)
    return y+(len(rows)-1)*lead
def head(mark,title):
    # Two facing gold leaves and a spine.
    for dx in (0,9):
        line(37+dx,33,44+dx,33,gold,1.5)
        line(37+dx,36,44+dx,36,gold,1.5)
        line(37+dx,39,44+dx,39,gold,1.5)
    line(45,31,45,42,navy,1.2)
    t(63,41,'H Y P E R T E X T',11,bold,navy)
    t(576,41,mark,10,bold,teal,350,'right')
    line(36,53,576,53,navy,1.1)
    t(36,90,title,30,'Title',navy)
def foot(mark):
    line(36,740,576,740)
    t(36,758,'BABEL ALPHA    /    CHRISTMAS 2026',9.4,bold,muted)
    t(576,758,mark,9.4,bold,muted,310,'right')
    c.showPage()
def stage(y,i,title,body):
    box(36,y-16,26,24,teal,6)
    t(49,y+1,str(i),14,bold,'#FFFFFF',20,'center')
    t(74,y+1,title,16.3,'Title',navy,500)
    para(74,y+21,body,l=499,z=13.2,lead=17.1,maxlines=2)

cards={int(d['NUMBER']):d for d in (json.loads(p.read_text())['content']
  for p in Path('series/2026-Q1/cards').glob('*/card.json'))}
assert len(cards)==90
b=cards[2]
assert (b['WORD'],b['HEBREW_TRANSLIT'],b['GREEK_TRANSLIT'])==('BUILD','banah','oikodomeo')
canvas('First-Turn','Your first turn')
head('YOUR FIRST TURN    /    2-6 PLAYERS','Keep BUILD or use it?')
para(36,114,'A Lot is a recipe. Fill the shared Chapter Lot to make a Page and score points.',z=14,maxlines=1)
box(36,132,540,79,sea)
t(50,153,'PRACTICE HAND     /     7 WORDS',10.5,bold,teal)
t(50,177,'EARTH, MIGHTY, SETH, KEEPER, STONE, HIGH and GRACE',14,bold,navy,510)
t(50,198,'You have no Letters yet. The shared Lot is Pentateuch. It needs one of each type.',13,'Body',ink,511)
t(36,236,'Find four matches in your hand. Which type is missing?',16.5,'Title',navy)
for j,i in enumerate([7,2,3,18,19]):
    x=36+j*109; missing=i==2
    box(x,249,104,64,sand if missing else gray,6,gold if missing else None)
    t(x+52,266,cards[i]['CARD_TYPE'],10,bold,gold if missing else muted,96,'center')
    t(x+52,287,cards[i]['WORD'] if not missing else '?',15,bold,navy,98,'center')
    t(x+52,304,'REVEAL NEXT' if missing else '#%03d'%i,9.4,bold,gold if missing else muted,94,'center')
stage(344,1,'Reveal BUILD from the Tower. It’s the VERB you need.',
      'Pass to keep BUILD and draw one more Word, ELDER. Neither ability fires. You now have nine cards. Activating BUILD would use up your only VERB.')
stage(413,2,'Skip hand activation this time.',
      'No Letters? You can still Record for free. Later, spend a Letter if an ability can find a missing type or help you go out. A TITLE can never replace a VERB.')
stage(482,3,'Record all five together.',
      'Lay EARTH, BUILD, MIGHTY, SETH and KEEPER face up as one Page. Their abilities stay quiet. That Page is worth 8. Take the first Page’s Record Wreath for +2.')
stage(551,4,'End by discarding GRACE.',
      'It would cost 3 points if you were caught holding it. That leaves STONE, HIGH and ELDER. With three or more players, offer the discard clockwise for Redeem.')
box(36,608,540,84,sand)
t(50,630,'When would I use BUILD instead?',16,'Title',gold)
para(50,651,'With a spare VERB, you might want its ability. Reveal the next four cards. Take one whose type appears on your own Portion, if possible. Put the rest back on top. BUILD goes to Sheol, the discard pile. Skip the extra draw.',l=511,z=12.8,lead=16.2,maxlines=3)
t(36,719,'After the turn, find BUILD on #002. Read the Hebrew banah and Greek oikodomeo.',13,'Quote',teal,540)
foot('FIRST TURN     /     1 OF 2')

head('KEEP BESIDE THE DECK    /    QUICK GAME','What can I do now?')
def block(y,title,s,n=3):
    t(36,y,title,16,'Title',navy)
    return para(36,y+19,s,l=540,z=13.1,lead=16.5,maxlines=n)
box(36,105,540,91,sea)
t(50,126,'ACTIVATE ONE WORD',10.5,bold,teal)
t(314,126,'RECORD A WHOLE RECIPE',10.5,bold,teal)
line(300,117,300,184,'#A0BCB2')
para(50,147,'On Reveal, pay the printed cost. From hand, also spend one Letter. Pay any cost in the text before the effect.',l=239,z=12.7,lead=16.2)
para(314,147,'Only one TITLE may stand for a NOUN or NAME per match. Say which. A TITLE in its own slot uses no swap.',l=250,z=12.7,lead=16.2)
t(36,220,'Rarity',12,bold,muted)
for x,r,p,h in [(225,'Common','0','1'),(324,'Uncommon','0','1'),(421,'Rare','1','2'),(523,'Glorious','2','3')]:
    t(x,220,r,12,bold,navy,90,'center')
    t(x,241,p,13,bold,teal,50,'center')
    t(x,260,h,13,bold,red,50,'center')
t(36,241,'Other Words to pay',12.5,'Body',ink,152)
t(36,260,'Points lost if held',12.5,'Body',ink,152)
line(36,270,576,270)
block(292,'Which cards can I take?','Put the Word and payment in Resolve, out of reach. For SODOM #038, set the top five of the Tower apart in Sheol. Take zero to three of just those five. Put one hand card under the Tower. Now move SODOM and its payment to Sheol.')
block(370,'Who chooses? Which dots count?','MIGHTY #003 lets you choose another player. They choose a Word to discard. Then you can take up to two from all of Sheol with at least four filled LORE dots each. GRACE has five and qualifies. BUILD has three. Ignore the other rows.')
block(448,'Pages or Letters?','Keep each new shared match as a Page. For a Portion, send the set to Sheol for Letters. Each Portion pays each person once per Chapter, even its owner. A trade or replacement resets that Lot. Spend new Letters on later turns or save them for 3 points each.')
block(526,'Who gets the discard in this version?','With 3+ players, offer only the End discard. Ask the next seat, then go clockwise. The first to accept takes it, once per player per Chapter. They owe one discard before their next Reveal. Nobody can claim that payment.')
box(36,589,540,113,sand)
t(50,610,'Going out & scoring',16,'Title',gold)
para(50,630,'Empty after End? Take the Empty Wreath. In Grace, each other player gets one last Record stage. You can earn both Wreaths. Each scores 2. Neither can be spent.',l=512,z=12.8,lead=16.2,maxlines=2)
para(50,668,'Count Pages still in play. A set of 5, 6 or 7 scores 8, 10 or 14. Add saved Letters and Wreaths. Subtract held costs. Highest total after three Chapters wins.',l=512,z=12.8,lead=16.2,maxlines=2)
t(36,722,'Tie for first? Only tied leaders play. No Portions. First shared match wins. Skip scoring.',12.5,'Body',teal)
foot('FIRST TURN     /     2 OF 2')
c.save()

# Each proof sample uses the same embedded JPEG as the delivered Faces PDF.
canvas('Print-Check','One-sheet legibility check')
head('OPTIONAL    /    BEFORE PRINTING THE DECK','Try three cards at the table')
para(36,116,'Print one side on US Letter at 100%. Turn off “Fit to page”. Use your usual table light.',z=13.2,maxlines=1)
rows={r['id']:r for r in json.loads((T.parent/'deck.json').read_text()) if r['deck']=='cards'}
pdf=(D/'Hypertext-Faces.pdf').read_bytes()
for j,i in enumerate([2,3,38]):
    r=rows[i]; path=Path(r['print'])
    gate=json.loads((T/('%03d-gate.json'%i)).read_text())
    assert gate['passed'] and gate['candidate']['sha256']==r['source_sha256']
    assert sha256(path.read_bytes()).hexdigest()==r['print_sha256']
    with Image.open(path) as src:
        assert src.size==(825,1125)
        data=BytesIO()
        src.crop((37,37,787,1087)).convert("RGB").save(data,'JPEG',quality=93,optimize=True,subsampling=0)
        assert data.getvalue() in pdf,('image stream changed',i)
        data.seek(0)
        c.drawImage(ImageReader(data),36+j*180,792-144-252,180,252)
    t(126+j*180,418,'#%03d    /    %s'%(i,r['label']),11,bold,navy,176,'center')
for x in (36,216,396,576):
    line(x,135,x,142,ink);line(x,398,x,404,ink)
for y in (144,396):
    line(29,y,34,y,ink);line(578,y,583,y,ink)
box(36,436,540,51,sea)
line(53,462,125,462,navy,1)
for x in (53,125):line(x,456,x,468,navy,1)
t(144,457,'This line should measure exactly 1 inch.',14,'Title',teal,418)
t(144,476,'Each card should measure 2½ × 3½ inches after cutting.',13,'Body',ink,420)
t(36,518,'Can you read these at arm’s length?',18,'Title',navy)
for j,(label,tip) in enumerate([
 ('BUILD','Read its full ability, then the two language lines at the bottom.'),
 ('MIGHTY','Read the whole ability. Compare the LORE threshold with its own dots.'),
 ('SODOM','Read the rarity and cost at top right. Find the word “those” in the ability.')]):
    y=546+40*j
    box(37,y-11,12,12,'#FFFFFF',1,teal)
    t(60,y,label,11.3,bold,teal,75)
    para(137,y,tip,l=437,z=12.7,lead=15,maxlines=2)
line(36,652,576,652)
para(36,676,'Check for a second border, clipped type or details lost in shadow. If a line is hard to read, use the card number in Hypertext-Reference.html for a larger version of the ability.',l=540,z=13.2,lead=17,maxlines=3)
foot('SAMPLE ONLY    /    KEEP OUT OF THE DECK')
c.save()
print('Three exact Faces image streams, matching masters and offline gate reports.')

