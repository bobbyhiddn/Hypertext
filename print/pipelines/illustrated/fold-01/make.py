from pathlib import Path
import json,io,hashlib,subprocess,re
from PIL import Image, ImageOps
from reportlab.pdfgen import canvas
from reportlab.pdfbase import pdfmetrics as fm
from reportlab.pdfbase.ttfonts import TTFont
from reportlab.lib.colors import HexColor as color
from reportlab.lib.utils import ImageReader
D=Path(__file__).resolve().parent
K=D.parents[1]/'christmas-2026'
S=Path('/home/cap/Code/Hypertext/.worktrees/christmas-2026')
P=D/'Hypertext-Deck-Box-Proof.pdf'
for f,n in zip('RBIA',['Serif-Regular','Serif-Bold','Serif-Italic','Sans-Regular']):
 fm.registerFont(TTFont(f,'/home/cap/Code/Hypertext-Game/assets/fonts/Liberation'+n+'.ttf'))
navy='#182a45';gold='#895719';ivory='#fbf6eb';ink='#202b3b';green='#14584e';sand='#b29461'
deck=json.loads((K/'checks/deck.json').read_text())
c=canvas.Canvas(str(P),pagesize=(792,612),invariant=1)
c.setTitle('Hypertext   /   Babel Alpha   •   Deck box folding proof')
c.setAuthor('Hypertext')
def box(x,t,w,h,k):
 c.setFillColor(color(k));c.rect(x,-t-h,w,h,stroke=0,fill=1)
def put(x,y,s,f='R',z=11,k=ink,m='l',limit=150):
 w=fm.stringWidth(s,f,z)
 if w>limit+.05: errors.append(('wide',s,w,limit))
 c.setFillColor(color(k));c.setFont(f,z)
 c.drawString(x-(w/2 if m=='c' else w if m=='r' else 0),-y,s)
def jewel(x,t,k):
 c.saveState();c.translate(x,-t);c.rotate(45);box(-2,-2,4,4,k);c.restoreState()
def picture(i,y,h):
 r=next(r for r in deck if r['deck']==('cards' if i>0 else 'lots') and r['id']==abs(i))
 p=S/r['print'];assert hashlib.sha256(p.read_bytes()).hexdigest()==r['print_sha256']
 im=Image.open(p);assert im.size==(825,1125)
 im=im.crop((37,37,787,1087)).convert('RGB')
 w=h*5/7;c.drawImage(ImageReader(im),85.5-w/2,-y-h,w,h)
def surround(p):
 c.saveState();c.translate(0,612)
 tint=navy if p<2 else green
 c.bookmarkPage(str(p));c.addOutlineEntry(['Learn the game','Try a turn','Playing at the table','Rulings and scoring'][p],str(p))
 put(54,30,'H Y P E R T E X T    /    F O L D I N G   P R O O F     •     '+['I   FRONT','I   BACK','II   FRONT','II   BACK'][p],'A',9,tint,limit=410)
 put(738,30,'US Letter landscape   /   100%   /   2-sided, flip on short edge','A',9,ink,'r',330)
 c.setStrokeColor(color(gold));c.setLineWidth(.56)
 for a in (54,738):
  for b in (63,549):
   q=1 if a==738 else -1;r=1 if b==549 else -1
   c.line(a+3*q,-b,a+13*q,-b);c.line(a,-b-3*r,a,-b-13*r)
 for y in (63,549):
  for x in [225,396,567]:
   c.line(x,-y+4,x,-y-4)
 for x in (54,738):c.line(x-4,-306,x+4,-306)
 put(54,572,'Cut the four outer edges from the front. With the cover up, fold the bottom half behind the top.', 'A',9,tint,limit=500)
 put(54,586,'Keep the cover facing you. Pleat the strip at the ticks, folding behind, forward, then behind from left to right.', 'A',9,tint,limit=523)
 c.setLineWidth(1);c.line(594,-577,738,-577)
 for x in (594,666,738):c.line(x,-573,x,-581)
 put(666,569,'2 inches at actual size','A',8,ink,'c')
 put(666,593,'Folded     2 3/8  ×  3 3/8 in','A',8.5,ink,'c')
 c.restoreState()
def lines(s,z):
 out=[];l=''
 for w in s.split():
  if fm.stringWidth((l+' '+w).strip(),'R',z)>147:out.append(l);l=''
  l=(l+' '+w).strip()
 return out+[l]
def panel(j,p,a):
 title,*body=a;tint=navy if p<2 else green
 c.saveState();c.translate(54+(j%4)*171,549-(j//4)*243)
 section=['I    /    LEARN','I    /    TRY IT','II    /    PLAY','II    /    LOOK UP'][p]
 num='%02d'%(8*(p%2)+j+1)
 if p%2==0 and j==0:
  box(5,5,161,233,tint)
  put(85.5,24,'B A B E L    /    A L P H A','A',8,ivory,'c')
  put(85.5,51,'Hypertext','B',26,ivory,'c')
  picture(-2 if p==0 else 2,61,116)
  put(85.5,200,title,'B',17,ivory,'c')
  put(85.5,220,body[0],'I',11.5,ivory,'c')
 else:
  box(5,5,161,233,ivory)
  put(12,22,section,'A',8.5,tint);put(159,22,num,'B',11,gold,'r')
  box(12,29,65,.6,sand);box(94,29,65,.6,sand);jewel(85.5,29,gold)
  put(12,51,title,'B',16,tint,limit=147)
  y=61
  for s in body:
   if isinstance(s,int):picture(s,y,90);y+=96
   elif s.startswith('='):
    box(12,y,147,21,tint);put(85.5,y+14,s[1:],'B',11,ivory,'c',144);y+=26
   elif s.startswith('/'):
    a,b=s[1:].split('|');put(12,y+10,a,'R',11.5,ink);put(158,y+10,b,'B',11.5,tint,'r',147-fm.stringWidth(a,'R',11.5)-3);y+=17
   else:
    for line in lines(s,11.5):put(12,y+9.5,line,'R',11.5,ink,limit=147);y+=13.65
    y+=5
  if y>237:errors.append(('tall',title,round(y-237,2)))
  free.append((round(237-y),title))
 c.restoreState()
errors=[];free=[]

pages=[
[
('I   The first Chapter','2–6 players   •   Open flat'),
('Aim for Pages','Each Lot shows a recipe for five, six or seven Words. Match the Lot in the middle to lay down a Page and score points.','Emptying your hand closes a Chapter. The highest total across all Chapters wins.','=Quick game   •   3 Chapters'),
('Set the table','Shuffle 90 Words face down as the Tower. Turn one up to start Sheol, the discard pile. Leave space beside it for cards in Resolve.','Shuffle the 30 Lots. Turn one up in the middle as the Chapter Lot. Deal a face-up Lot to each player. This is their Portion.'),
('Deal seven','Deal seven Words to each player. Keep hands private. Choose a starter and go clockwise.','Use a pencil to track scores, Letters, used Portions, Wreaths and Redeem debts in view. Start with none.','Read across each row. Turn the sheet over for a practice turn.'),
('1   Reveal','Show the top Word from the Tower. Choose one path.','=Use its ability','Pay the printed cost and any written costs. Spend no Letter. Take no extra draw.','=Keep the Word','Add it to your hand and draw one more. Neither activates.'),
('2   Activate','You may now use a Word in your hand. Spend one Letter plus all its costs. Repeat as often as you can pay.','Set the Word and its payment cards in Resolve. They are out of reach until the ability ends. Then put them in Sheol.','This applies to Reveal too.'),
('3   Record','Show an exact match from hand for any Lot. These Words do not activate. You can make several matches.','For the shared Lot, keep the set face up as a Page. First Page earns the Record Wreath.','For a Portion, discard the set for Letters to use on later turns.'),
('4   End','Discard one Word if you can. With three or more players, offer that discard for Redeem. See sheet II, panel 08.','Check your hand after resolving Redeem. Empty? Take the Empty Wreath and move to Grace. Otherwise play passes clockwise.','=Grace and score   •   II, 05–07')
],
[
('Try a turn','Imagine Pentateuch in the middle. Your seven Words are EARTH, MIGHTY, SETH, KEEPER, STONE, HIGH and GRACE.','You have no Letters. You need a VERB to complete the five types shown on Pentateuch.','=The Tower reveals BUILD'),
('Keep BUILD',2,'You need its type. Pass on the ability. Keep BUILD and draw ELDER too. You now hold nine Words.'),
('Make the match','Skip Activate. You have no Letter. Record these five Words as a Page.','/Noun|EARTH','/Verb|BUILD','/Adjective|MIGHTY','/Name|SETH','/Title|KEEPER','=Pentateuch   •   8 points'),
('Finish the turn','Take the Record Wreath if your Page was first. Discard GRACE at End. Offer it for Redeem with three or more players.','You keep STONE, HIGH and ELDER. The next player starts their turn.','=9 less 5 less 1 leaves 3'),
('Who draws?',63,'You activate CANAAN. The player you choose shows a card and keeps it. You draw two Words.'),
('Count the hands','Just before CANAAN’s effect, you each have seven cards in hand. After the effect you have nine. The other player still has seven.','With MIGHTY, the chosen player instead discards a Word of their choice. You may then take up to two Words from Sheol with LORE of four or more each.'),
('Can a TITLE fit?','One TITLE per match may replace a missing NOUN or NAME. Say which role it fills. It cannot replace a VERB or ADJECTIVE.','Two TITLEs can fill the TITLE and NAME slots on Pentateuch. Only one is wild. They cannot fill two missing NOUNs.'),
('Choose a game','/Quick|3 Chapters','/Standard|6 Chapters','/Epic|12 Chapters','One set seats two to six. For seven or more shuffle a second set of Words into the Tower. Use just one Lot deck.','Keep sheet II open for costs, scoring and close calls.')
],
[
('II   At the table','Turn guide   •   Open flat'),
('Every turn','Pay any Redeem debt before you Reveal.','=1   Reveal','Use the top Word for its costs or keep it and draw one more.','=2   Activate','From hand, spend one Letter plus costs per use. Repeat if you wish.'),
('Pay in Words','Pay this many other cards from hand each time you activate, even at Reveal.','/Common|0','/Uncommon|0','/Rare|1','/Glorious|2','Pay written costs too. Keep the Word and payments in Resolve until finished.'),
('Record and End','=3   Record','Match the shared Lot as often as you can. Each Portion pays you once per Chapter. A trade or replacement resets that Portion for everyone.','=4   End','Discard one if able. Resolve Redeem. Empty now? Close the Chapter.'),
('Grace','Only the active player can close, after End. Each other player gets one final Record stage clockwise. No other stages.','Repeat shared matches freely. Used Portions stay used. Count new Pages and Letters. No second Empty Wreath.','=Now score once'),
('Lot rewards','/Shared Lot|Page points','/5 Words|8','/6 Words|10','/7 Words|14','=Portion   •   visitor / owner','/5 or 6 Words|1 / 2 Letters','/7 Words|2 / 3 Letters','Read the first value for their Portion, the second for yours.'),
('Your score','Add Pages you still have, 3 per saved Letter and 2 per Wreath. You may earn both Wreaths.','Subtract for each Word left in hand. Negative totals count.','/Common or Uncommon|1','/Rare|2','/Glorious|3','=Example on back   •   13'),
('Redeem','Skip with two players. Only the normal End discard is offered. Start at the next seat clockwise. First to accept keeps it. Each player can accept once per Chapter.','Mark a debt. Discard one before your next Reveal. No one may take this payment.')
],
[
('Read an ability','Pay costs first. Required targets must exist. Follow the legal steps in order. Specific card text overrides general rules. A prohibition wins over permission.','Draw into hand without activating. Discard to Sheol. Ability discards never open Redeem.'),
('Pips and draws','Read filled dots for LORE, CONTEXT and COMPLEXITY. Hidden cards have no stats until revealed.','Tower empty on a draw? Shuffle Sheol into a new Tower. Leave out cards in Resolve and a discard still on offer. Draw as many as you can.'),
('Sealed Pages','An ability may read types, counts or pips in a Page. Individual Words stay put. If you pay a whole Page, discard it all and lose its points.','An ability that activates a Word skips the Letter fee. Pay its printed cost. That Word cannot activate another.'),
('COVENANT','It waits face up outside hand, Pages and Sheol. When anyone makes a Page, resolve it once and discard COVENANT.','It lets you activate a Word in that new Page, even an opponent’s. Pay its cost. The Word stays in place and the Page keeps its value.'),
('Add it up','/One five-card Page|+8','/Two saved Letters|+6','/One Wreath|+2','/One Rare in hand|−2','=14 points','Add your score to your running total. Spent Letters and Portion matches add no points of their own.'),
('Reset','Set aside the shared Lot. It cannot repeat this game. Return the Portions and shuffle the remaining Lots.','Gather every Word, including Pages and waiting cards. Count 90 per set. Clear all counters, debts, marks and temporary effects. Keep running scores.'),
('Next Chapter','Move the starter one seat clockwise. Repeat setup with a fresh Tower, a new shared Lot and a fresh Portion for each player.','=After the last Chapter','Highest total wins. Emptying your hand can earn a Wreath, but another player can still win.'),
('A tie for first','Only tied leaders play the Matthias tiebreaker. Shuffle Words, turn one up for Sheol and deal seven each. Turn up a new shared Lot. Deal no Portions.','Play normal turns. The first to Record the shared Lot wins immediately. Skip scoring.')
]]
for p,side in enumerate(pages):
 assert len(side)==8
 surround(p)
 for j,a in enumerate(side):panel(j,p,a)
 c.showPage()
c.save()
print('layout issues',errors,'tightest',sorted(free)[:6])

