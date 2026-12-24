from base import *
s=(T/'verify.py').read_text()
helpers='import re,tempfile,xml.etree.ElementTree as ET\n'+s[s.index('def run_cmd'):s.index('def checkrecord')]
test=s[s.index("d=root/'draft01'"):]
for before,after in [("root/","base/"),("draft01","trial01"),("draft02","trial02"),("paper01","print03"),("paper02","print04"),("Hypertext-Panels","Hypertext-Boxes"),("['l002','w008','w004','w003']","cards"),("('original','A','B','C')","('original','D','E','F')"),('b<120 or a>372','b<126 or a>378'),("heads,*(lot if k=='l002' else word)","names,*(award if k=='l002' else sample)"),("'Layout proof only.'","'Reading in hand'"),('x,120,180,252','x,126,180,252'),('checkrecord(','validate('),('2265','2279'),('(x,2279)','(x,2291)'),('[500,1549]','[525,1574]'),('inspect/pages.jpg','checks/pages.jpg')]:
 test=test.replace(before,after)
(base/'verify.py').write_text((base/'compare.py').read_text()+'\n'+helpers+test)
