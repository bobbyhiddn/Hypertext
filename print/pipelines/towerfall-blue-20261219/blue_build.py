from pathlib import Path
import re
def update(filename,fun):
 p=Path(filename)
 old=p.read_text()
 s=fun(old)
 assert s!=old
 p.write_text(s)
def convert(s):
 return re.sub(r'\b(ocean|scaled_not_used|back|rail|knot|woven|seal|crown)\(1(?=,|\))',r'\g<1>(0',s).replace('light[1]','light[0]').replace('metal[1]','metal[0]')
def tray(s):
 a,b=s.split('def tray():');b,c=b.split('def mock():')
 return a+'def tray():'+convert(b)+'def mock():'+c
def box(s):
 # Preserve both short wall captions while using the same Word artwork for every wall.
 a,b=s.split('def inner(')
 a=a.replace('def shelf(n,w,h,role):','def shelf(n,w,h,role,wall):').replace("v if n==0 else","v if wall!='south' else")
 b=b.replace('ocean(1 if insert else 0,*size)','ocean(0,*size)').replace("shelf(int(not front and name in ['west','south']),ww,hh,'lid' if front else 'base')","shelf(0,ww,hh,'lid' if front else 'base',name)")
 assert "shelf(0," in b and "wall!='south'" in a
 return a+'def inner('+convert(b)
update('tower.py',tray)
update('box.py',box)
update('ORDER.txt',lambda s:s.replace('Use the Outside field for the insert.', 'Use this blue edition for the lid, base and insert. Replace the previous\ngreen insert in the existing Outside field.').replace('ribbon gap below the silver','ribbon gap below the gold'))
update('compare.py',lambda s:s.replace('Inside the tray','Word back · insert'))
update('indexer.py',lambda s:s.replace('The punchout boards are wider','Use the blue Word artwork on the lid, base and tarot insert. The punchout boards are wider'))
update('packing.py',lambda s:s.replace('Three printed surfaces','Blue Word artwork on all three surfaces').replace('Tray floor','Blue tarot insert'))
