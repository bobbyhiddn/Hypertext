"""Parchment, fillets and separators. No fonts or text rendering on the faces."""
from anchor import *
from PIL import ImageColor
bronze='#76502D'
honey='#BF8A43'
gilt='#F3CA7E'
shadow='#512F1D'
def corner(l,t,r,b,a):
    return [(l+a,t),(r-a,t),(r,t+a),(r,b-a),(r-a,b),(l+a,b),(l,b-a),(l,t+a)]
def knot(d,x,y,n=5):
    for a,col in ((n,bronze),(n-2,gilt),(n-4,bronze)):
        if a>0:d.polygon([(x-a,y),(x,y-a),(x+a,y),(x,y+a)],col)
def wing(d,cx,y,x0,x1,radius):
    for l,r in ((x0,cx-radius),(cx+radius,x1)):
        d.line((l,y,r,y),honey,2)
        knot(d,r if r<cx else l,y,5)
def split(d,x0,x1,y):
    cx=(x0+x1)//2
    wing(d,cx,y,x0,x1,15)
    knot(d,cx,y,7)
def panel(out,rect,fill,deep=False):
    d=ImageDraw.Draw(out)
    x,y,r,b=rect
    colors=[shadow,honey,gilt,bronze,fill] if deep else [bronze,gilt,honey,fill]
    for i,tone in enumerate(colors):
        d.polygon(corner(x+i,y+i,r-i,b-i,12-i),tone)
    # Modulate the stock from a blank swatch of this exact face.
    tile=im.crop((157,661,410,682))
    require(tile.getchannel('R').getextrema()[0]>=165)
    q=8; w,h=r-x-2*q,b-y-2*q
    detail=tile.convert('L').resize((w,h),Image.Resampling.BICUBIC)
    rgb=ImageColor.getrgb(fill)
    tint=Image.merge('RGB',tuple(detail.point(lambda v:max(0,min(255,round(k+(v-202)*.14)))) for k in rgb))
    # Match the source's warmer stock beneath the study area. Leave the
    # high contrast heading band and play surface light. Set the taper
    # from the available border and its half-width, outside the text.
    if not deep:
        amber=Image.new('RGB',(w,h),'#FFD792')
        mix=Image.new('L',(1,h))
        mix.putdata([round(84*min(1,max(0,(j-36)/43))) for j in range(h)])
        tint=Image.composite(amber,tint,mix.resize((w,h)))
    edge=Image.new('L',(w,h))
    band=ImageDraw.Draw(edge)
    for j in range(18):
        band.rectangle((j,j,w-1-j,h-1-j),outline=round(113*(1-j/18)**2))
    tint=Image.composite(Image.new('RGB',(w,h),'#EAB866'),tint,edge)
    out.paste(tint,(x+q,y+q))
def canvas(name,dy):
    out=im.copy()
    d=ImageDraw.Draw(out)
    # The comparison changes only the inner box, leaving the top, gutter,
    # identifiers, stat marks, external rail and bottom cap in place.
    mat=im.crop((157,661,410,682)).resize((929,794),Image.Resampling.BICUBIC)
    out.paste(mat,(52,635))
    if name=='wide':
        require(-318<=dy<=-313)
        out.paste(im.crop((52,1235,981,1437)),(52,1235+dy))
        panel(out,(56,1125,980,1428),'#FFFCF1')
        d.line((518,1134,518,1419),honey,2)
        for x in (287,750):split(d,x-195,x+195,1283)
        for y in (1140,1283,1413):knot(d,518,y)
    else:
        require(dy==0)
        out.paste(im.crop((52,1233,981,1429)),(52,1233))
        panel(out,(500,635,980,923),'#FFFCF1')
        panel(out,(500,928,980,1231),'#FFFCF1')
        for y in (775,1086):split(d,547,933,y)
    l,t,r,b=SPECS[name]['rect']
    panel(out,(l,t,r,b),'#FFF9E6',True)
    if name=='wide':
        wing(d,518,662,116,920,106)
        split(d,316,720,778)
    else:
        wing(d,275,672,81,468,105)
        split(d,101,448,954)
    return out
