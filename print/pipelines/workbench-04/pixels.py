"""Compare browser screenshots with registered high-resolution masters using masks and measured spans."""
from archive import *
from PIL import ImageChops,ImageFilter
import sys
def test(actual,ref,bounds,radius,cut):
    ax=actual.getchannel('R');rx=ref.getchannel('R')
    window=2*radius+1
    def missing(a,b):
        near=b.filter(ImageFilter.MinFilter(window))
        return ImageChops.multiply(a.point(lambda c:255 if c<cut else 0),near.point(lambda c:255 if c>=151 else 0))
    absent=missing(rx,ax);extra=missing(ax,rx)
    strength=[]
    for box in bounds:
        a=ax.crop(box);b=rx.crop(box)
        assert a.size==b.size
        assert b.getextrema()[0]<141 and a.getextrema()[0]<151,box
        strength.append(a.getextrema()[1]-a.getextrema()[0])
    return [absent.histogram()[255],extra.histogram()[255],min(strength)]
def trim_box(b):return [31+round(b[0]*689/1024),8+round(b[1]*1034/1536),31+round(b[2]*689/1024),8+round(b[3]*1034/1536)]
def compare(mode):
    cap=D/'checks'/mode/'pixels';run=D/'build01/registration'
    rows={}
    for path in sorted(cap.glob('??-w*.png')):
        tag=path.stem
        r=json.loads((run/(tag+'.json')).read_text());bounds=r['layout']['boxes']
        img=Image.open(path).convert('RGB')
        assert img.size==(1679,1050)
        native=Image.open(run/(tag+'-native.png')).convert('RGB')
        trim=Image.open(run/(tag+'-trim.png')).convert('RGB')
        # Exclude the outside gold rule from the enlarged, intentionally unframed panel.
        panel=img.crop((757,6,1672,592));basis=native.crop((59,641,974,1227))
        a=test(panel,basis,[(l-59,t-641,u-59,v-641) for l,t,u,v in bounds],1,105)
        card=img.crop((0,0,750,1050))
        b=test(card,trim,[trim_box(t) for t in bounds],2,90)
        rows[tag]=[a,b,sha(path.read_bytes())]
        if sum(a[:2]+b[:2]):print(tag,a,b)
    print(len(rows),'weakest spans',*[min(t[j][2] for t in rows.values())for j in (0,1)])
    assert len(rows)==40
    assert all(a[:2]==b[:2]==[0,0]for a,b,d in rows.values())
    (cap/'diff.json').write_text(json.dumps(rows,indent=1))
    if mode=='served':assert (cap/'diff.json').read_bytes()==(D/'checks/local/pixels/diff.json').read_bytes()
if __name__=='__main__':compare(sys.argv[1])
