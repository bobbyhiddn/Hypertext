"""Deterministic template for the approved Christmas raster edition."""
import json,sys,hashlib
from pathlib import Path
from PIL import Image,ImageChops,ImageFilter,ImageOps,ImageStat
root=Path(__file__).resolve().parent
F=root.parent.parent
R=F/'whole-face-01/review'
S=R/'series/2026-Q1'
sources=R/'operator_review/ppaug-046-offline'
def digest(path):return hashlib.sha256(path.read_bytes()).hexdigest()
def pixels(img):return hashlib.sha256(img.tobytes()).hexdigest()
def read(path):return json.loads(path.read_text())
def write(path,data):
 path.write_text(json.dumps(data,indent=1,ensure_ascii=False,sort_keys=True,allow_nan=False)+'\n')
def require(valid,*message):
 if not valid:raise ValueError(*message)
edition=read(sources/'edition.json')['cards']
def master(key):
 row=edition[key]
 for kind in ('source','print'):
  require(digest(R/row[kind])==row[kind+'_sha256'],key,kind,'changed master')
 im=Image.open(R/row['source'])
 require(im.size==(1024,1536) and im.mode=='RGB',key,im.mode,im.size)
 return im
def cropprint(im):
 require(im.size==(825,1125))
 return im.crop((37,37,787,1087))
def box(q):
 xs,ys=zip(*q)
 return (min(xs),min(ys),max(xs)+1,max(ys)+1)
def components(im,rect,limit=155):
 x0,y0,x1,y1=rect
 ch=im.getchannel('R').crop(rect)
 todo={(x0+i%ch.width,y0+i//ch.width) for i,c in enumerate(ch.tobytes()) if c<limit}
 while todo:
  group=[todo.pop()]
  for x,y in group:
   for dx in [-1,0,1]:
    for dy in [-1,0,1]:
     a=(x+dx,y+dy)
     if a in todo:todo.remove(a);group.append(a)
  yield box(group),sorted(group)
