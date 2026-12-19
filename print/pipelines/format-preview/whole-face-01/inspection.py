"""Contact sheets for visual comparison, never generation inputs."""
from pathlib import Path
import json
from PIL import Image
here=Path(__file__).resolve().parent
deck=json.load(open(here.parent/'contours/baseline/protected-inputs.json'))['inputs']
def show(keys,path,cols,area,sz):
 dst=Image.new("RGB",(cols*sz[0],((len(keys)+cols-1)//cols)*sz[1]),"white")
 for j,k in enumerate(keys):
  with Image.open(here/'review'/deck[k]['source']) as im:
   dst.paste(im.crop(area).resize(sz,Image.Resampling.LANCZOS),((j%cols)*sz[0],(j//cols)*sz[1]))
 dst.save(here/path)
show(['w036','w049','w058','w076'],'art.png',2,(40,30,984,560),(944,530))
for i in range(5):
 show(['l%03d'%j for j in range(1+i*6,7+i*6)],'see%d.png'%i,3,(0,0,1024,1536),(620,930))
if __name__=='__main__':
 for k,r in deck.items():
  if r['role']=='Lot':print(k,r['label'],*r['manuscript_only'].values(),sep=' | ')
