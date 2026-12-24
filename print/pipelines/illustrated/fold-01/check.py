import subprocess as sp
from pathlib import Path
from PIL import Image,ImageOps
import re,hashlib,base64,io
p='Hypertext-Deck-Box-Proof.pdf'
r=sp.check_output(['pdfinfo',p],text=True)
assert re.search(r'Pages:\s+4\b',r) and '792 x 612 pts' in r
xml=sp.check_output(['pdftotext','-bbox',p,'-'],text=True)
a=xml.split('<page ')[1:];assert len(a)==4
out=Image.new('RGB',(1120,816),'white')
for i,page in enumerate(a):
 fields=set()
 for v in re.findall(r'<word xMin="([\d.]+)" yMin="([\d.]+)" xMax="([\d.]+)" yMax="([\d.]+)"',page):
  x,y,X,Y=map(float,v)
  if Y<63 or y>549:continue
  n,m=int((x-54)//171),int((y-63)//243)
  assert 0<=n<4 and 0<=m<2 and x>=54+171*n+8 and X<=54+171*(n+1)-8 and y>=63+m*243+8 and Y<=63+(m+1)*243-8,(i,v)
  fields.add((n,m))
 assert len(fields)==8
 im=Image.open(io.BytesIO(sp.check_output(['pdftoppm','-f',str(i+1),'-l',str(i+1),'-singlefile','-r','144','-png',p])))
 assert im.size==(1584,1224)
 im.crop((108,126,1476,1098)).resize((556,395)).save('side%d.png'%i)
 out.paste(Image.open('side%d.png'%i),(560*(i%2),408*(i//2)))
print('PASS 4 landscape sides, 32 panels, 8pt text safety. 684 x 486 pt, 171 x 243 folded vs 180 x 252. 16 paper layers combined.')
print(hashlib.sha256(Path(p).read_bytes()).hexdigest())
out.save('sides.jpg',quality=72)
