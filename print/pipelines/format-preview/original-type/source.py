from pathlib import Path
from PIL import Image,ImageDraw,ImageOps,ImageChops
from hashlib import sha256
from statistics import median
from collections import Counter
from functools import lru_cache
import json,math,itertools
base=Path(__file__).resolve().parent
out=base/'checks'
repo=Path('/home/cap/Code/Hypertext/.worktrees/christmas-2026')
series=repo/'series/2026-Q1'
manifest=json.loads((base.parents[1]/'christmas-2026/checks/deck.json').read_text())
cards={('w' if r['deck']=='cards' else 'l')+str(r['id']).zfill(3):r for r in manifest if r['id']}
lots={f"l{r['id']:03}":r for r in json.loads((series/'lots/manifest.json').read_text())['lots']}
def get(k,src=False):
 r=cards[k]; key='source' if src else 'print'; path=repo/r[key]
 assert sha256(path.read_bytes()).hexdigest()==r[key+'_sha256']
 im=Image.open(path)
 if src:return im.convert('RGB')
 assert im.size==(825,1125)
 return im.crop((37,37,787,1087)).convert('RGB')
def content(k):
 if k.startswith('w'):return json.loads((repo/cards[k]['source']).parents[1].joinpath('card.json').read_text())['content']['ABILITY_TEXT']
 return lots[k]
if __name__=='__main__':
 for k in ['w003','w004','l002','l027','l001']:
  print(k,get(k,True).size,content(k));im=get(k)
  im.save(out/(k+'.png'))
  print('row ticks (interior min,median,max, number under 120, number over 145)')
  for y in (range(425,545,5) if k[0]=='w' else list(range(200,340,10))+list(range(500,660,10))):
   z=list(im.crop((90,y,660,y+1)).convert('L').getdata()); print(y,min(z),int(median(z)),max(z),sum(x<120 for x in z),sum(x>145 for x in z))
