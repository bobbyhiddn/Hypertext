from counters import *
from proof import label,line,pdf,place,ruler
import xml.etree.ElementTree as xml
import subprocess,collections,re
rows=json.loads((C/'coins.json').read_text())
Q=D/'Proofs'
def crop(t,s=1):
 a=I.open(out/'Wreaths/Both-Rings.png')
 x=187.5;y,ri,ro=[(114,0,75),(377,75,112.5),(714,112.5,150)][t]
 size=int(2*ro);v=a.crop((round(x-ro),round(y-ro),round(x-ro)+size,round(y-ro)+size)).convert('RGBA')
 mask=I.new('L',(size*4,size*4));d=ImageDraw.Draw(mask)
 circle(d,ro,ro,ro,255)
 if ri:circle(d,ro,ro,ri,0)
 v.putalpha(mask.resize(v.size,lan));return v
def cutcoin(j,b):
 im=I.open(out/rows[j]['files'][b]['file']).crop((38,38,263,263)).convert('RGBA')
 mask=I.new('L',(900,900));circle(ImageDraw.Draw(mask),112.5,112.5,112.5,255)
 im.putalpha(mask.resize(im.size,lan));return im
def plate():
 a=I.new('RGB',(1900,1705),'#eee8d7')
 ink(a,950,67,'LETTERS     /     WREATHS',44,'b',shade[0],6)
 for n in range(2):
  x=482+935*n
  ink(a,x,153,['HEBREW    /    22','GREEK    /    24'][n],34,'s',shade[n],5)
  for j in range(len(letters[n])):
   xy=(83+n*935+(j%5)*168,224+(j//5)*179);k=j+n*22
   c=I.new('RGB',(250,250));c= cutcoin(k,0).resize((139,139),lan)
   a.paste(c,xy,c)
   r=cutcoin(k,1).resize((76,76),lan)
   a.paste(r,(xy[0]+93,xy[1]+73),r)
   ink(a,xy[0]+197//2,xy[1]+161,labels[n][j],21,'b',shade[n])
 d=ImageDraw.Draw(a);d.line((51,1154,1848,1154),fill='#b39e7d',width=3)
 for t,x,head,sub in [(2,365,'Record Wreath','First Page   /   +2'),(1,950,'Empty Wreath','Go out   /   +2'),(0,1535,'Starter','Optional   /   No points')]:
  v=crop(t);v=v.resize((v.width,v.height),lan)
  a.paste(v,(x-v.width//2,1356-v.height//2),v)
  ink(a,x,1569,head,47,'b',shade[0]);ink(a,x,1631,sub,36,'i',shade[0])
 a.save(Q/'Hypertext-Pieces.jpg',quality=96,subsampling=0)
def sheet():
 fn=Q/'Hypertext-Cut-Test.pdf'
 c=pdf(fn,'Hypertext  |  Actual-size coins and Wreaths  ·  US Letter',(612,792))
 for b in [0,1]:
  label(c,34,748,'HYPERTEXT     /     TOWERFALL',12,'Label','l',shade[0])
  label(c,578,748,['FACE     1 / 2','BACK     2 / 2'][b],11,'Label','r',shade[0])
  label(c,34,708,'46 Letters and two Wreaths',28,'Head')
  label(c,34,685,'US Letter   •   Portrait   •   Actual size (100%)   •   Duplex on the long edge   •   Cut from the face',10)
  line(c,34,670,578,670)
  for j,row in enumerate(rows):
   x=68+68*(j%8);x=612-x if b else x;y=628-79*(j//8)
   v=cutcoin(j,b)
   white=I.new('RGB',v.size,'white');white.paste(v,(0,0),v)
   place(c,white,(x-27,y-27,54,54),98)
   label(c,x,y-38,row['language'][0]+('%02d'%row['number'])+'  '+row['name'],8,'Label','c')
  line(c,34,179,578,179)
  for i,x in [(2,85),(1,211),(0,330)]:
   if b:x=612-x
   v=crop(i)
   r=v.width*.12;w=I.new('RGB',v.size,'white');w.paste(v,(0,0),v)
   place(c,w,(x-r,125-r,2*r,2*r),98)
   label(c,x,73,['Starter','Empty   +2','Record   +2'][i],10,'Head','c')
  ruler(c,422 if not b else 46,130)
  label(c,306,39,'Coins are worth one Letter each. Both rings have open centers. The arrow marks the starter if you wish.',10,'Label','c')
  c.showPage()
 c.save()
 listing=subprocess.check_output(['pdfimages','-list',str(fn)],text=True).splitlines()[2:]
 assert len(listing)==98 and all(k.split()[12:14]==['300','300'] for k in listing),(len(listing),listing[0])
def audit():
 for k,count in [('MediumCircleChit',60),('BullseyeChit',80)]:
  spec=json.loads((D/'ref'/(k+'.json')).read_text());assert spec['flip_along']=='vertical'
  root=xml.parse(D/'ref'/(k+'-pattern.svg')).getroot()
  assert root.attrib['viewBox']=='0 0 234 378'
  paths=[v.get('d') for v in root.iter() if v.tag.endswith('path')]
  pieces=collections.Counter(float(re.findall(r'[0-9]+\.6',t)[-1]) for t in paths)
  assert len(paths)==count and pieces==({26.6:60} if count==60 else {35.6:16,26.6:32,17.6:32}),pieces
  print(k,'cut arcs by radius minus tab',pieces)
 assert [ord(r['files'][0]['glyph']) for r in rows]==[i for i in range(0x5d0,0x5eb) if i not in [0x5da,0x5dd,0x5df,0x5e3,0x5e5]]+[i for i in range(0x391,0x3aa) if i!=0x3a2]
 assert {c for r in rows for c in r['files'][1]['glyph']}==set('אבגדהוזחטיךלםןסעףץקרשת')|set(map(chr,range(0x3b1,0x3ca)))
 for row in rows:
  for v in row['files']:
   p=out/v['file'];assert sha(p)==v['sha256'] and v['radius']<=67
   a=I.open(p);assert a.size==(300,300) and a.mode=='RGB'
 assert len(set(q['sha256'] for r in rows for q in r['files']))==92
 assert I.open(out/'Wreaths/Both-Rings.png').size==(375,900)
if __name__=='__main__':plate();audit();sheet()
