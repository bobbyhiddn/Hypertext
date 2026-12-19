from pathlib import Path
p=Path('tower.py')
s=p.read_text()
s=s[:s.index('def tray():')]+'''def rail(n,w,h):
 a=back(n).crop((56,446,109,819)).transpose(T.ROTATE_90)
 a=scaled(a,round(h*373/53))
 out=I.new('RGB',(w,h))
 for j in range(0,w,a.width):
  out.paste(a if j//a.width%2==0 else ImageOps.mirror(a),(j,0))
 return out
def mid(im,t,x,y,edge=0):
 a=round(x-t.width/2);b=round(y-t.height/2)
 if edge:mount(im,t,a,b,edge)
 else:im.paste(t,(a,b))
 return a,b,a+t.width,b+t.height
def tray():
 # Both halves are cropped from a single proportionally scaled master.
 im=ocean(1,853,1463)
 m=scaled(back(1),663); x=426
 mount(im,m.crop((0,0,663,608)),95,23,9)
 mount(im,m.crop((0,617,663,m.height)),95,1074,12)
 # A narrow woven hem at each end. Keep the recess for the ribbon clear.
 for y in [632,1057]:
  mid(im,rail(1,588,27),x,y,5)
 for y in [861,1027]:
  mid(im,knot(1,323),x,y,4)
 for u in [69,783]:
  for t,h in [(72,563),(1053,337)]:
   a=rail(1,h,25).transpose(T.ROTATE_90)
   mount(im,a,u-12,t,5)
 ink(im,x,924,'In the beginning was the Word',45,'i',light[1],limit=669)
 ink(im,x,985,'JOHN 1:1',33,'s',metal[1],7)
 return im
'''+s[s.index('def mock()'):]
s=s.replace("ink(out,950,65,'HYPERTEXT    /    TOWERFALL',45,'b',shade[0],6)","ink(out,950,65,'CARD BACKS      /      PACKAGING      /      FOLIOS',32,'s',shade[0],6)")
p.write_text(s)
p=Path('design.py');s=p.read_text().replace('Babel Alpha','Towerfall')
s=s[:s.index('def cover(i,')]+"""import tower
def cover(i,name,sub):
 original,lines=tower.cover(sheet)
 bg=tower.ocean(sheet,863,1500)
 bg.paste(original,(38,38))
 im.paste(bg,(0,0))
 for txt,z,box in lines:
  rec.append(dict(panel=tag,txt=txt,px=z,box=box))
 p=tower.parent(sheet)
 artlog['parent'+str(sheet)]=dict(file=str(p),sha256=digest(p))
def banner(x,section,i):
 base=tower.ocean(sheet,825,156)
 # The printed top and lower hems run into bleed. The panel number is always within the fold.
 a=tower.rail(sheet,825,28)
 base.paste(a,(0,48))
 im.paste(base,(start,0))
 put(x,97,section,35,'a',tower.light[sheet],'l',3)
 put(x+705,97,('I' if sheet==0 else 'II')+'  /  %02d'%i,36,'b',tower.light[sheet],'r')
 med=tower.seal(sheet,70)
 tower.mid(im,med,x+478,116,6)
 im.paste(tower.ocean(sheet,825,68),(start,1432))
 im.paste(a,(start,1432))
""" +s[s.index('def wrap('):]
p.write_text(s)
p=Path('make.py');s=p.read_text()
s=s[:s.index(" put(x,y,section")]+""" banner(x,section,i)
 title=title.upper()
 fs=61
 while face(fs,'b').getlength(title)>697:fs-=1
 put(x,184,title,fs,'b',tint)
"""+s[s.index(' for z in range'):]
s=s.replace("put(x,y,*v,'b',brass)","put(x,y,*v,'b',brass if sheet==0 else '#0b5143')")
s=s[:s.index(' if y-gap<=1315:')]+s[s.index(' info.append('):]
s=s.replace('  for j in range(4):\n   start=', '''  for y in (0,1432):
   im.paste(tower.ocean(sheet,3375,156 if y==0 else 68),(0,y))
   im.paste(tower.rail(sheet,3375,28),(0,48 if y==0 else y))
  for j in range(4):
   start=''')
p.write_text(s)
p=Path('panels.py');s=p.read_text().replace('3   Check for a match','3   Record a match').replace('A full set can make a Page for the middle Lot or earn Letters for a Portion. Use each Word once.','For the middle Lot, lay a full set face up as a Page. For an unused Portion, send the set to Sheol for Letters. Use each Word once.').replace('One short? Save the matching types. Nothing close? Keep flexible Words. You can skip Record.', 'One short? Save those matches. No set? Keep types that fit several Lots. You may skip Record.').replace('Discard one if able. Turn over for Redeem and an empty hand (08).','Discard one if able. With 3+, offer it for Redeem. Empty? Go to Grace (08).').replace('Play your hand','Play your hand').replace('Use the revealed ability','Use the revealed ability').replace('Look at the middle Lot and everyone’s Portions. Which types can you cover? Keep your hand private.', 'Check your hand against the middle Lot and all Portions. Keep it private.').replace('Turn one Word face up to start Sheol','Turn the top Word face up to start Sheol').replace('choose a length','choose a length')
p.write_text(s)
p=Path('table.py');s=p.read_text().replace('With three players, your neighbor claims it','At a table of three, the next player claims it').replace('Example. Pass on HEAR.','Example  ·  Pass on HEAR.').replace('Suppose you discard your last Word, EARTH. At a table of three, the next player claims it','With three players, suppose you discard your last Word, EARTH. Your neighbor claims it')
p.write_text(s)
