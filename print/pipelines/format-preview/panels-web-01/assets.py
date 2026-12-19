"""Turn the PDF producer's placements into screen positions. No rendered text from fonts."""
from pathlib import Path
import sys
base=Path(__file__).resolve().parent
T=base.parent/'template-02'
sys.path.insert(0,str(T))
from export import *
from PIL import ImageDraw
from math import ceil,floor
import zlib,base64,hashlib
D=T/'draft01'
readback=read(T/'verification.json')
pins=read(T/'manifest.json')
def checked(p):
    require(digest(p)==pins['outputs'][str(p.relative_to('/home/cap'))]['sha256'])
    return read(p)
def get(k,g,v):return checked(D/f'{k}-{g}{v}.json')
def pack(d):return base64.b64encode(zlib.compress(json.dumps(d,separators=(',',':')).encode(),9)).decode()
def make(scale=.69):
    atlas=Image.new('RGB',(600,520),'white')
    y=3;tiles={};recipes={}
    for k in ('w003','w004','w008'):
        im,h,ts,rep,cc,hc=stone() if k=='w008' else samples(k)
        # One set of intact words, shared between the six placements.
        if k=='w008':print('stone',[(t['b'],t['id']) for t in ts])
        row=[];x=3;height=0
        for t in [h]+ts:
            tile=t['tile'];a,b,r,d=t['b']
            w=ceil(tile.width*scale);n=ceil(tile.height*scale)
            if x+w>=599:y+=height+2;x=3;height=0
            flat=Image.new('RGB',tile.size,'white')
            flat.paste(tile,(0,0),tile.getchannel('A'))
            small=flat.resize((w,n),Image.Resampling.LANCZOS)
            atlas.paste(small,(x,y));row.append([x,y,w,n,tile.width,tile.height])
            x+=w+2;height=max(height,n)
        y+=height+3;tiles[k]=row
        styleset=[]
        for g in (15,20):
            for v in 'ABC':
                z=get(k,g,v)
                marks=[(round(s['xy'][0]*2),round(s['xy'][1]*2)) for line in z['tiles'] for s in line]
                require([s['mask'] for line in z['tiles'] for s in line]==[t['digest'] for t in [h]+ts])
                styleset.append(marks)
        recipes[k]=styleset
    require(y<atlas.height,y)
    return atlas.crop((0,0,600,y)),tiles,recipes
if __name__=='__main__':
    for s in (.57,.68,.77):
        im,boxes,m=make(s)
        print(s,im.size,len(pack([boxes,m])))
        for q in [32,43,54]:
            path=base/'work'/f'ink-{s}-{q}.avif'
            im.save(path,quality=q,speed=4,max_threads=2)
            print(q,path.stat().st_size)
