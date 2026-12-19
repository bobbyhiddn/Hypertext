"""MIGHTY, colour study. Reuse the sealed typesetting and change only the stock."""
from pathlib import Path
import sys, random, json
ROOT=Path(__file__).resolve().parent
G=ROOT.parent/'mighty-geometry-01'
sys.path.insert(0,str(G))
import comparison as c, compose, verify
from PIL import Image, ImageDraw, ImageStat, ImageChops, ImageFilter, ImageOps
im=c.im
require=c.require
old_canvas=compose.canvas
previous,previous_trim,base=c.build('column',0)
sheet=G/'first/MIGHTY.png'
require(c.digest(sheet)=='3e3883ac2b138db525c262eb92fbc2ff3859fe16bd081eaac64835b3ac6a1453')
require(Image.open(sheet).crop((1590,109,2340,1159)).tobytes()==previous_trim.tobytes())
require(base['trim']==json.loads((G/'first/measurement.json').read_text())['proofs']['column']['trim'])
zone=(52,635,981,1233)
samples=[(91,1091,206,1190),(363,1091,489,1190),(550,1091,621,1190),
         (877,1092,946,1190),(757,88,925,214)]
bands=[(105,795,409,820),(140,865,389,895),(648,868,902,894),(115,929,405,959),
       (143,1261,425,1280),(115,662,405,682)]
def swatch(box):
    patch=im.crop(box)
    require(patch.getchannel('R').getextrema()[0]>=200,'unclean swatch',box)
    return patch
def stock():
    # Overlap, rotate and feather unlettered portions of this card at near-native scale.
    rng=random.Random(303)
    sources=[swatch(b) for b in samples]
    paper=Image.new('RGB',(929,598))
    for y in range(-24,598,64):
        for x in range(-24,929,64):
            p=rng.choice(sources)
            side=min(p.width,p.height,rng.randint(75,97))
            u=rng.randrange(1+p.width-side)
            v=rng.randrange(1+p.height-side)
            p=p.crop((u,v,u+side,v+side)).rotate(90*rng.randrange(4))
            if rng.getrandbits(1):p=ImageOps.mirror(p)
            p=p.resize((88,88),Image.Resampling.BICUBIC)
            ramp=Image.new('L',(1,88))
            ramp.putdata([min(255,round(i*255/23)) for i in range(88)])
            m=ImageChops.multiply(ramp.resize(p.size),ramp.rotate(90,expand=True).resize(p.size))
            paper.paste(p,(x,y),m)
    require(paper.getchannel('R').getextrema()[0]>190,'paper edge')
    return paper
def framed():
    # Sample the actual rails in the framed language panel. The crossrail is the
    # original OT/NT join. Keep the cut corners and their shadows away from text.
    out=im.copy()
    out.paste(stock(),zone)
    def inset(src,dst,fade=''):
        x,y,r,b=dst
        p=im.crop(src).resize((r-x,b-y),Image.Resampling.LANCZOS)
        if not fade:out.paste(p,(x,y));return
        mask=Image.new('L',p.size,255)
        pen=ImageDraw.Draw(mask)
        for i in range(6):
            a=round(255*(i+1)/7)
            if 'l' in fade:pen.line((i,0,i,p.height),a)
            if 'r' in fade:pen.line((p.width-i-1,0,p.width-i-1,p.height),a)
            if 't' in fade:pen.line((0,i,p.width,i),a)
            if 'b' in fade:pen.line((0,p.height-i-1,p.width,p.height-i-1),a)
        out.paste(p,(x,y),mask)
    for a,b,u,v in [(52,80,52,80),(499,538,478,517),(956,981,956,981)]:
        inset((a,1078,b,1207),(u,640,v,1233),'r' if u==52 else 'l' if v==981 else 'lr')
    # Split top rail derives from the top edge of the original, compressed only
    # vertically to clear the scriptural headings on this layout.
    inset((52,637,981,657),(52,635,981,647))
    inset((52,657,85,677),(52,647,85,665),'rb')
    inset((945,657,981,677),(945,647,981,665),'lb')
    inset((501,1044,537,1068),(479,641,516,665),'lrb')
    inset((113,890,981,922),(496,911,981,943),'tb')
    inset((942,890,981,922),(942,911,981,943),'ltb')
    for a,b in [(52,88),(946,981)]:inset((a,1219,b,1233),(a,1219,b,1233),'t')
    d=ImageDraw.Draw(out)
    c.wing(d,275,672,81,468,105)
    for a,b,y in [(101,448,954),(547,933,775),(547,933,1086)]:c.split(d,a,b,y)
    return out
if __name__=='__main__':
    background=framed()
    background.crop(zone).save(ROOT/'paper.png')
    print('Source and on-screen proof match. Base paper', ImageStat.Stat(background.crop((97,690,470,928))).mean)

