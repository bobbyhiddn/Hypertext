from PIL import Image
from pathlib import Path
import json
F=Path(__file__).resolve().parents[2]
R=F/'whole-face-01/review'
C=R/'series/2026-Q1/cards/003-mighty'
p=Image.open(C/'outputs/card_1024x1536.png')
arr=[(268,686,363,742),(494,686,589,742),(848,686,943,742),(590,711,685,767),(213,711,308,767),(777,711,872,767)]
out=Image.new('RGB',(2*95*7+2,3*56*7+4),'white')
for i,box in enumerate(arr):
 out.paste(p.crop(box).resize((95*7,56*7),Image.Resampling.NEAREST),((i%2)*667,(i//2)*394))
out.save(F/'template-01/inspect/contact.png')
for x,X in ((276,291),(312,328),(860,875)):
 print(x,X)
 for y in range(709,723):
  print(y,' '.join('%3d'%p.getpixel((u,y))[0] for u in range(x,X)))
d=json.loads((F/'whole-face-02/words.json').read_text())['w003']['15']
print(str(d)[:2100])
