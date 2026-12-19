"""Validate the exact registered tiles, with no second subpixel transform."""
from PIL import Image,ImageChops,ImageFilter
def marks(tiles,pos,im,tr):
    counts=[]
    for (tile,dx,dy),(x,y) in zip(tiles,pos,strict=True):
        u=x+dx;v=y+dy;w,h=tile.size
        mask=tile.getchannel('A')
        core=ImageChops.multiply(mask.point(lambda a:255 if a==255 else 0),tile.getchannel('R').point(lambda a:255 if a<=51 else 0))
        assert core.getbbox()
        delta=ImageChops.difference(im.crop((u,v,u+w,v+h)),tile.convert('RGB'))
        assert not Image.composite(delta,Image.new('RGB',(w,h)),core).getbbox()
        l=31+int(u*689/1024)-3;t=8+int(v*1034/1536)-3
        sample=tr.getchannel('R').crop((l,t,l+w+6,t+h+6)).filter(ImageFilter.MinFilter(5))
        n=0
        for i,p in enumerate(core.tobytes()):
            if p:
                a=31+int((u+i%w+.5)*689/1024)-l
                b=8+int((v+i//w+.5)*1034/1536)-t
                assert sample.getpixel((a,b))<142,(u,v,a,b,'trim')
                n+=1
        counts.append(n)
    assert min(counts)>0
    return sum(counts),counts
