from pathlib import Path
from PIL import Image,ImageFont,ImageDraw,ImageStat
import hashlib, json
dest=Path(__file__).resolve().parent
base=dest.parent
repo=Path('/home/cap/Code/Hypertext/.worktrees/christmas-2026')
series=repo/'series/2026-Q1'
manifest=json.loads((base.parent/'christmas-2026/checks/deck.json').read_text())
cards={('w' if r['deck']=='cards' else 'l')+str(r['id']).zfill(3):r for r in manifest if r['id']}
ref=json.loads((base/'site/read-data.js').read_text().split('=',1)[1].strip()[:-1])
def trim(k):
 r=cards[k]
 path=repo/r['print']
 assert hashlib.sha256(path.read_bytes()).hexdigest()==r['print_sha256']
 im=Image.open(path)
 assert im.size==(825,1125)
 return im.crop((37,37,787,1087)).convert('RGB')
if __name__=='__main__':
 combos=Image.new('RGB',(1550,30*82),'#ede5d5')
 for k,row in cards.items():
  if k[0]=='w':
   i=int(k[1:])-1
   c=json.loads((repo/row['source']).parents[1].joinpath('card.json').read_text())['content']
   assert ref[k]['body']==c['ABILITY_TEXT'],k
   im=trim(k).crop((45,417,705,565)).resize((348,78));x=385*(i//30);y=82*(i%30)
  else:
   i=int(k[1:])-1
   im=trim(k).crop((45,428,705,748)).resize((348,168));x=1155;y=82*i
   if i%2: continue
   im=im.resize((348,157))
  combos.paste(im,(x+30,y))
  ImageDraw.Draw(combos).text((x,y+32),k,fill='#121222')
 combos.save('checks/overview.jpg',quality=88)
 print('checked all 120 hashes, 90 Word abilities')
 print((series/'lots/manifest.json').read_text()[:1580])
 for font in ('NotoSans-SemiCondensedMedium.ttf','NotoSans-CondensedMedium.ttf','NotoSans-Condensed.ttf','NotoSerif-Condensed.ttf','DejaVuSans.ttf','LiberationSerif-Regular.ttf'):
  try:print(font,ImageFont.truetype(font,24).getbbox("x"))
  except Exception as ex:print(font,ex)
