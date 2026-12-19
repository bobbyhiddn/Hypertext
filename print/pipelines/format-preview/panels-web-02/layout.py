"""One screen atlas built directly from ink used by the checked D/E/F pages."""
from pixels import *
sys.path.insert(0,str(B))
from play import tokens
from base import master, pixels
from PIL import ImageFilter
import zlib,base64
def pack(obj):
 return base64.b64encode(zlib.compress(json.dumps(obj,separators=(',',':')).encode(),9)).decode()
def table(keys,s):
 rows={};x=y=2;n=0
 sprite=Image.new('RGB',(760,1200),'white')
 def place(tile):
  nonlocal x,y,n
  w,h=tile.size;W,H=round(w*s),round(h*s)
  if x+W>=758:y+=n+3;x=2;n=0
  pos=[x,y,W,H,w,h]
  sprite.paste(tile.resize((W,H),Image.Resampling.LANCZOS),(x,y));x+=W+3;n=max(n,H)
  return pos
 for k in keys:
  im,h,ts,_,_,_=tokens(k,'D')
  loc=[];pos=[];study=[];windows=[]
  for t in [h,*ts]:
   rgba=t['tile']
   flat=Image.new('RGB',rgba.size,'white')
   flat.paste(rgba,(0,0),rgba.getchannel('A'))
   loc.append(place(flat))
  for g in [15,20]:
   for v in 'DEF':
    z=read(B/f'trial01/{k}-{g}{v}.json')
    words=[u for ln in z['tiles'] for u in ln]
    require([w['mask'] for w in words]==[u['digest'] for u in [h,*ts]])
    pos.append([[round(w['xy'][0]*2),round(w['xy'][1]*2)] for w in words])
    fields=[a for a in z['fields'] if a['role'].startswith(('ot','nt'))]
    if not windows:
     for f in fields:
      a,t,r,b=f['src']
      raw=im.crop((a-2,t-2,r+2,b+2));l,u,rr,d=f['window']
      m=Image.new('L',raw.size);m.paste(255,(max(0,l-a+2),max(0,u-t+2),min(raw.width,rr-a+2),min(raw.height,d-t+2)))
      dark=raw.getchannel('R').point(lambda q:255 if q<145 else 0)
      sel=ImageChops.multiply(dark,m)
      require(sel.histogram()[-1]==f['count'],k,f['role'],f['count'],sel.histogram()[-1])
      paper=Image.new('RGB',raw.size,'white')
      paper.paste(raw,(0,0),ImageChops.multiply(sel.filter(ImageFilter.MaxFilter(3)),m))
      windows.append(place(paper))
    if g==15:study.append([f['dst'][:2] for f in fields])
    else:require(study['DEF'.index(v)]==[f['dst'][:2] for f in fields])
  rows[k]=[loc,pos,windows,study]
 require(y+n<1198)
 return sprite.crop((0,0,760,y+n+2)),pack(rows)
if __name__=='__main__':
 for keys in [['w003'],['w003','w004']]:
  for s in [.83,.72,.65]:
   a,q=table(keys,s);print(keys,s,a.size,len(q))
   for n in [34,45]:
    p=base/'work'/f'ink-{len(keys)}-{s}-{n}.avif'
    a.save(p,quality=n,speed=4,max_threads=2)
    print(n,p.stat().st_size,'cost',len(q)+p.stat().st_size)
