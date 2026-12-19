"""Two US Letter leaves. Every printed card and detail is a single unchanged image.
Guides never touch an image. Ribbon and label diagrams encode lengths, never game art."""
from fixed import get
from ribbon_check import study
from reportlab.pdfgen import canvas
from reportlab.lib.colors import HexColor as color
from reportlab.pdfbase import pdfmetrics as fm
from reportlab.pdfbase.ttfonts import TTFont
from reportlab.lib.utils import ImageReader
from pathlib import Path
import json, hashlib
from PIL import Image
base=Path(__file__).resolve().parent
fonts=Path('/home/cap/Code/Hypertext-Game/assets/fonts')
for tag,name in [('R','Serif-Regular'), ('B','Serif-Bold'), ('I','Serif-Italic'), ('S','Sans-Regular')]:
 fm.registerFont(TTFont(tag,str(fonts/('Liberation'+name+'.ttf'))))
navy='#162940';ink='#233549';gold='#865021';green='#116154';paper='#FBF7EE';rule='#DACBB2'
wheat='#F1E5CC';sea='#E2EFE8';clay='#9A3F26'
pdf=base/'Hypertext-Lot-Study.pdf'
p=canvas.Canvas(str(pdf),pagesize=(612,792),invariant=1,initialFontName='R')
p.setTitle('Hypertext  /  The fifth sign and the ribbon fold')
p.setAuthor('Hypertext   •   Print studies')
index={'labels':[],'images':[]}
def text(x,top,s,size=12,f='R',c=ink,align='left',limit=532):
 w=fm.stringWidth(s,f,size)
 x=x-{'left':0,'middle':w/2,'right':w}[align]
 assert w<=limit and x>=29 and x+w<=583,(s,w,x)
 p.setFillColor(color(c));p.setFont(f,size);p.drawString(x,792-top,s)
 index['labels'].append([p.getPageNumber(),s])
def box(x,y,w,h,c):
 p.setFillColor(color(c));p.rect(x,792-y-h,w,h,fill=1,stroke=0)
def line(x,y,X,Y,c=rule,s=.75):
 p.setStrokeColor(color(c));p.setLineWidth(s);p.line(x,792-y,X,792-Y)
def plate(k,x,t,rect=None,scale=1):
 im=get(k)
 assert im.size==(750,1050)
 if rect:im=im.crop(rect)
 w,h=im.width*.24*scale,im.height*.24*scale
 p.drawImage(ImageReader(im),x-w/2,792-t-h,w,h)
 index['images'].append([p.getPageNumber(),k,rect,x-w/2,t,w,h,im.width,im.height,
                         hashlib.sha256(im.convert('RGB').tobytes()).hexdigest(),scale])
def head(n,slug,title,sub):
 box(0,0,612,792,paper)
 box(0,0,612,8,navy);box(0,8,612,2,'#B78146')
 text(38,39,'H Y P E R T E X T',11,'B',navy)
 text(574,39,'PRINT STUDY     /     LOTS      •      0'+str(n)+'   OF   02',9,'S',gold,'right')
 line(38,50,574,50)
 text(38,72,slug,9,'S',green)
 text(37,106,title,31,'B',navy)
 text(38,129,sub,13,'I')
def foot(n):
 line(38,720,574,720)
 line(40,744,184,744,navy,1.75)
 for x in (40,112,184):line(x,739,x,749,navy,1.5)
 text(112,764,'2 inches',10,'S',navy,'middle')
 text(574,744,'US Letter   /   Print at 100%   /   Measure the bar first',10.5,'S',navy,'right')
 text(574,763,'Christmas originals and spacing measurements only',11,'I',green,'right')
 p.showPage()
data=json.loads((base/'lots.json').read_text())
ch=data['l019']['15']['row']
assert ch['missing'] and ch['fits'] and ch['min_gap']==8 and ch['sign_width'][3]==16
assert ch['source_labels'][4][0]-ch['source_labels'][3][2]==4
assert ch['centers'][4]-ch['centers'][3]-(ch['widths'][4]+ch['widths'][3])/2==32
head(1,'THE SIX-CARD LOTS','A place for the fifth sign','Look between the two pen icons. Both Lots call for two adjectives in a row.')
for k,x,cap,title in [('l019',168,'CHORUS    /    FOUR SIGNS','Only a narrow space divides the labels.'),
                      ('l023',444,'JUBILEE    /    FIVE SIGNS','A plus sign separates the same pair.')]:
 plate(k,x,150)
 text(x,422,cap,10,'S',gold,'middle')
 text(x,441,title,11.5,'R',ink,'middle',250)
 # Two undisturbed slot rows at twice the physical size. Identical cut windows.
 plate(k,x,455,(345,510,605,627),2)
line(306,151,306,513)
text(306,531,'Original cards at print size above   /   Details at twice print size below each card',9.5,'S',green,'middle')
line(38,549,574,549)
text(38,578,'Where the extra space comes from',19,'B',navy)
text(38,601,'Moving the six slots sideways would leave 32 source pixels between the two enlarged labels.',12.5)
text(38,618,'That gives a 16-pixel plus sign eight pixels of clear space on each side. Both labels grow 15%.',12.5)
box(38,637,536,64,sea)
text(52,658,'CURRENT GAP',9,'S',green)
text(52,685,'4 pixels',20,'B',navy)
line(171,648,171,690,'#91B1A4')
text(190,658,'PLANNED GAP',9,'S',green)
text(190,685,'32 pixels',20,'B',navy)
text(340,661,'This is a spacing test. CHORUS still',12,'R')
text(340,680,'needs a new, complete card proof.',12,'R')
foot(1)

head(2,'THE REWARD RIBBON','A shallower fold','The ribbon can keep its full width if the gold tips take up less room at either end.')
q=data['l027']['15']['ribbon']
assert q['inner']==552 and q['tails']==36 and q['side']==7.55
assert all(v['15']['ribbon']['notch_limit']==16 and v['15']['ribbon']['old_notch_clearance']==-5.5 for v in data.values())
plate('l027',146,151)
text(146,422,'CREATION    /    PRINT SIZE',9.5,'S',gold,'middle')
text(269,168,'The tightest of 30 ribbons',18.5,'B',navy)
def para(y,lines):
 for i,s in enumerate(lines):text(269,y+17*i,s,12.4,'R',ink,'left',305)
para(194,['At 15% larger, the first line on CREATION needs',
          '537 pixels after spacing. The current center has',
          '507. Widening it alone would put the gold edge',
          'through the inward tip of the fold on every Lot.'])
plate('l027',420,265,(65,201,690,377),2)
text(420,365,'ORIGINAL RIBBON    /    TWICE PRINT SIZE',9,'S',gold,'middle')
para(392,['A 552-pixel center leaves a little over seven pixels',
          'on each side of the widest line.'])
line(38,440,574,440)
text(38,466,'How the same width divides up',18.5,'B',navy)
text(38,488,'The bands measure space only. Each pale end includes the gold edges, the notch and a clear gap.',12)
for y,name,inner in [(516,'Current',507),(554,'Larger by 15%',552),(592,'Larger by 20%',576)]:
 text(38,y+5,name,11.5,'B',navy)
 tail=(624-inner)/2
 x=146;u=414/624
 box(x,y-12,414,24,wheat)
 box(x+tail*u,y-12,inner*u,24,green if inner==552 else navy)
 text(353,y+4,str(inner)+' px',10.5,'S','#FFFFFF','middle')
 for xx in (x+tail*u/2,x+414-tail*u/2):
  text(xx,y+3,f'{tail:g}',8.3,'S',navy,'middle')
text(38,628,'Full ribbon width    624 pixels at 300 pixels per inch    /    2.08 inches',10,'S',gold)
box(38,646,536,56,sea)
text(51,667,'Try 15% first.',12.8,'B',green)
text(137,667,'A 14-pixel notch would leave eight pixels of navy between the gold edges.',12.1)
text(51,686,'At 20%, the notch could be only four pixels deep. The fold would almost disappear.',12.1)
foot(2)
p.save()
(base/'lotpaper-index.json').write_text(json.dumps(index,indent=1))

