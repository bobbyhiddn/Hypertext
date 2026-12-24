from pathlib import Path
from hashlib import sha256
import json,io,subprocess as sp
from reportlab.pdfgen.canvas import Canvas
from reportlab.pdfbase import pdfmetrics as fm
from reportlab.pdfbase.ttfonts import TTFont
from reportlab.lib.colors import HexColor
from reportlab.lib.utils import ImageReader
from PIL import Image
D=Path(__file__).resolve().parent
P=D/'Hypertext-First-Chapter.pdf'
K=D.parent/'christmas-2026'
S=Path('/home/cap/Code/Hypertext/.worktrees/christmas-2026')
for t,n in zip('RBIA',['Serif-Regular','Serif-Bold','Serif-Italic','Sans-Regular']):
 fm.registerFont(TTFont(t,'/home/cap/Code/Hypertext-Game/assets/fonts/Liberation'+n+'.ttf'))
navy='#182a45';gold='#895719';cream='#fbf6eb';ink='#202b3b';sage='#14584e';line='#b29461'
c=Canvas(str(P),pagesize=(612,792),invariant=1)
c.setAuthor('Hypertext')
c.setTitle('Hypertext • A first Chapter | Illustrated proof')
def box(x,y,w,h,k):
 c.setFillColor(HexColor(k));c.rect(x,792-y-h,w,h,fill=1,stroke=0)
def put(x,y,s,f='R',z=15,k=ink,w=510,mid=False):
 a=fm.stringWidth(s,f,z)
 if a>w:raise ValueError((a,w,s))
 c.setFillColor(HexColor(k));c.setFont(f,z);c.drawString(x-a/2 if mid else x,792-y,s)
def par(x,y,w,s,end,z=15,lead=20):
 l=''
 for a in s.split()+['']:
  if not a or fm.stringWidth((l+' '+a).strip(),'R',z)>w:
   assert y<=end,(s,y,end)
   put(x,y,l,w=w,z=z);y+=lead;l=''
  l=(l+' '+a).strip()
def rule(y):
 box(48,y,246,.7,line);box(318,y,246,.7,line)
 c.saveState();c.translate(306,792-y);c.rotate(45);c.setFillColor(HexColor(gold));c.rect(-3,-3,6,6,fill=1,stroke=0);c.restoreState()
def page(i,title,tag):
 c.bookmarkPage(str(i));c.addOutlineEntry(title,str(i))
 box(0,0,612,792,cream);box(0,0,612,13,navy);box(0,16,612,1,line)
 put(48,53,'H Y P E R T E X T','B',13,navy);put(564-fm.stringWidth(tag,'A',10),53,tag,'A',10,gold)
 rule(69);put(48,119,title,'B',38,navy)
 rule(729);put(48,752,'BABEL ALPHA     /     ILLUSTRATED PROOF     •     CHRISTMAS CARDS','A',9,navy);put(550,753,str(i).zfill(2),'B',13,gold)
def row(y,h,s,end,x=48,w=516):
 put(x,y,h,'B',20,sage,w);par(x,y+24,w,s,end)
def band(y,s):
 box(48,y,516,52,navy);put(306,y+32,s,'I',17,cream,490,True)
def card(i,x,y,deck='cards'):
 r=next(v for v in data if v['deck']==deck and v['id']==i)
 p=S/r['print'];assert sha256(p.read_bytes()).hexdigest()==r['print_sha256']
 im=Image.open(p);assert im.size==(825,1125)
 im=im.crop((37,37,787,1087)).convert('RGB')
 c.drawImage(ImageReader(im),x,792-y-252,180,252)
data=json.loads((K/'checks/deck.json').read_text())
page(1,'A first Chapter','THE QUICK GAME     /     2–6 PLAYERS')
put(48,154,'Collect Words. Match a Lot. Write a Page.','I',22,gold)
card(2,384,188,'lots')
row(205,'Read the shared Lot','Each symbol asks for one type of Word. Pentateuch needs five different types. Lay all five down together to make a Page worth 8 points.',319,48,306)
row(349,'Play three Chapters','The player with the highest total wins. Emptying your hand closes a Chapter. Someone else can still outscore you.',444,48,306)
rule(468)
row(508,'Build the Tower','Shuffle the 90 Words face down. Turn the top Word face up to start Sheol, the discard pile. Deal seven private Words to each player. Leave space for cards being resolved. This space is called Resolve.',599)
row(642,'Deal the Lots','Shuffle the 30 Lots. Turn one up in the middle. Give each player a face-up Lot called a Portion. Start with no Letters or Wreaths. Choose a starter and play clockwise.',712)
c.showPage()
page(2,'Keep BUILD or use it?','A PRACTICE TURN     /     WORD 002')
par(48,155,514,'Your seven Words are EARTH, MIGHTY, SETH, KEEPER, STONE, HIGH and GRACE. You have no Letters. Pentateuch is in the middle.',192)
card(2,48,218)
row(238,'1   Reveal BUILD','You need a VERB. Pass on its ability to keep BUILD and draw one more Word, ELDER. Neither ability fires. You have nine cards.',348,254,310)
row(383,'2   Skip activation','You have no Letter to spend on a Word in your hand. You can still make a Page.',468,254,310)
row(516,'3   Record the whole match','Lay EARTH, BUILD, MIGHTY, SETH and KEEPER face up as a Page. Their abilities stay quiet. Take the Record Wreath for the first Page.',591)
row(626,'4   Discard GRACE to end','With three or more players, offer it for Redeem. You keep STONE, HIGH and ELDER.',696)
put(48,708,'If you keep that Page, it scores 8 points. The Wreath adds 2.','I',16,gold)
c.showPage()
page(3,'Who draws the cards?','READING AN ABILITY     /     WORD 063')
card(63,384,157)
row(179,'You activate CANAAN','You choose another player. That player reveals a card. You draw two Words.',277,48,310)
row(312,'Now count the hands','If you each held seven before the effect, you now have nine. The other player still has seven.',406,48,310)
band(444,'Revealing a Word lets everyone see it. The player keeps it.')
row(550,'Compare MIGHTY','You choose another player. They choose which Word to discard. Then you can take up to two Words from Sheol with at least four filled LORE dots on each. GRACE qualifies. BUILD has only three.',641)
par(48,680,516,'Keep the active Word and its payment in Resolve until the whole ability is over. Then move them to Sheol.',713)
c.showPage()
page(4,'At the table','QUICK REFERENCE     /     THREE CHAPTERS')
row(165,'Reveal, then activate','Reveal one Word. Pay its costs to use it now for zero Letters, or keep it and draw one more. Each activation from hand costs one Letter plus its costs. Pay 0, 0, 1 or 2 other cards for Common, Uncommon, Rare or Glorious. Pay written costs too.',278)
row(306,'Record complete matches','Keep each shared match as a Page. For a Portion, discard the set to earn Letters for later turns. Each Portion pays each player once per Chapter. A trade or replacement resets it.',398)
band(417,'Visitor / owner     •     5 or 6 Words pay 1 / 2     •     7 Words pay 2 / 3')
row(508,'End and Redeem','Discard one if you can. With three or more players, offer it clockwise. The first to accept takes it, once per player per Chapter. They discard before their next Reveal. Nobody can claim that payment.',600)
row(637,'Close the Chapter','Empty after End? Take the Empty Wreath. In Grace, everyone else gets one last Record stage clockwise. Then score.',707)
c.showPage()
page(5,'Count what remains','SCORING     /     AFTER GRACE')
row(166,'Pages, Letters and Wreaths','Score the Pages you still have. Five Words score 8 points, six score 10 and seven score 14. Add 3 for every saved Letter and 2 for each Wreath. You can earn both Wreaths.',264)
row(305,'Words left in hand','Subtract 1 for each Common or Uncommon, 2 for each Rare and 3 for each Glorious. Your total can fall below zero.',381)
band(400,'One five-card Page, two Letters, one Wreath and one Rare')
put(306,489,'8   +   6   +   2   −   2   =   14 points','B',23,navy,516,True)
row(549,'Start the next Chapter','Add scores once. Set the shared Lot aside. Return Portions to the Lot deck. Gather all Words, even Pages and waiting cards. Clear counters and debts. Shuffle and deal again. Move the starter one seat clockwise.',661)
put(48,699,'After three Chapters, the highest total wins. See the tie rule on page 6.','I',15,gold)
c.showPage()
page(6,'Close calls','TABLE RULINGS     /     QUICK GAME')
row(173,'Can two TITLEs fill two missing NOUNs?','No. Only one TITLE can stand in for a NOUN or NAME per match. Say which slot it fills. A TITLE in its own slot uses no substitution.',267)
row(306,'Can I use the same Lot twice?','Record another complete match on the shared Lot to make another Page. Each Portion still pays you only once, even your own. A replacement or trade resets that Portion for everyone.',402)
row(453,'What if the leaders tie?','Only tied leaders play again. Shuffle the Words, turn one up to start Sheol and deal seven to each. Reveal a new shared Lot without Portions. The first shared match wins immediately. Skip scoring.',575)
rule(600)
put(48,641,'About this proof','B',18,navy)
par(48,664,514,'These examples use the existing Christmas faces at actual size. The larger lettering is being tested separately. Keep the full rules and score sheet with this guide.',715,13,17)
c.showPage()
c.save()
sp.run(['pdftotext',str(P),str(D/'pages.txt')],check=True)
parts=(D/'pages.txt').read_text().split(chr(12))
assert len(parts)==7 and all(len(x)>350 for x in parts[:6])
print([len(x) for x in parts],P.stat().st_size)
sp.run(['pdftoppm','-scale-to','385','-png',str(P),str(D/'small')],check=True)
out=Image.new('RGB',(915,790),'#cdbea3')
for i in range(6):out.paste(Image.open(D/('small-%s.png'%(i+1))),((i%3)*305+4,(i//3)*395+4))
out.save(D/'pages.jpg',quality=70)


