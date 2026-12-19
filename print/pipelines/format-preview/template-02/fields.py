"""Versioned role assignments shared across both Christmas panel templates."""
from settings import *
from functools import lru_cache
from math import ceil,floor
from collections import Counter
from statistics import median

def rect_of(raw,level=118,reverse=False):
    return raw.getchannel('R').point(lambda v:255 if (v>level if reverse else v<level) else 0).getbbox()

def translate(b,x,y):
    return [b[0]+x,b[1]+y,b[2]+x,b[3]+y]

def erase(image,rect,selection,reverse=False):
    """Reconstruct paper from neighboring uncovered material in the same field."""
    crop=image.crop(rect)
    require(crop.size==selection.size)
    keep=ImageOps.invert(selection.filter(ImageFilter.MaxFilter(3)))
    vis=Image.new('RGB',crop.size)
    vis.paste(crop,(0,0),keep)
    # Normalized local samples avoid any bleeding from old ink into paper.
    tiles=[]
    for r in [6,12,25,45,95]:
        avg=ImageFilter.BoxBlur(r)
        tiles.append((vis.filter(avg),keep.filter(avg)))
    local=crop.copy()
    for i,v in enumerate(keep.tobytes()):
        if v:continue
        q=i%crop.width,i//crop.width
        for data,m in tiles:
            n=m.getpixel(q)
            if n>55:break
        require(n>4,'empty paper samples',q)
        rgb=data.getpixel(q)
        local.putpixel(q,tuple(min(255,round(255*c/n)) for c in rgb))
    if not reverse:
        # Clamp isolated sharpening specks to the surrounding parchment.
        base=crop.filter(ImageFilter.MaxFilter(7)).filter(ImageFilter.GaussianBlur(7))
        local=ImageChops.darker(local,base)
    soft=local.filter(ImageFilter.GaussianBlur(4.5 if reverse else 4.0))
    matte=selection.filter(ImageFilter.MaxFilter(13)).filter(ImageFilter.GaussianBlur(2))
    image.paste(Image.composite(soft,local,matte),rect[:2])

def shift_field(im,src,dst,mask,dx=0,dy=0):
    """Integer translations preserve the original color even through fine strokes."""
    if dx or dy:
        l,t,r,b=src
        if r-l<=243 and l>=400:
            # Use real unprinted paper from the same horizontal band. The
            # shadow against the rule must be at the same y on both sides.
            side=im.crop((r+4,t,2*r-l+4,b))
            require(side.getchannel('R').getextrema()[0]>=126,'heading paper',src)
            m=mask.filter(ImageFilter.MaxFilter(15)).filter(ImageFilter.GaussianBlur(3))
            im.paste(side.transpose(Image.Transpose.FLIP_LEFT_RIGHT),(l,t),m)
        else:
            outer=(max(70,l-5),t,min(966,r+5),b)
            s=Image.new('L',(outer[2]-outer[0],b-t))
            s.paste(mask,(l-outer[0],0))
            erase(im,outer,s)
    m=mask.filter(ImageFilter.MaxFilter(3)).filter(ImageFilter.BoxBlur(.42))
    m=ImageChops.lighter(m,mask)
    im.paste(dst,(src[0]+dx,src[1]+dy),m)

def role(im,out,name,text,source,dx=0,dy=0,other_x=0,level=126,reverse=False):
    raw=im.crop(source)
    mask=raw.getchannel('R').point(lambda v:255 if (v>level if reverse else v<level) else 0)
    box=mask.getbbox()
    require(box and isinstance(text,str) and text.strip(),name,'missing ink or content')
    a,b,r,d=box
    key=translate(box,source[0],source[1])
    if other_x:dx=other_x-key[0]
    target=translate(key,dx,dy)
    require(target[0]>=71 and target[2]<=970,name,key,target)
    # All masks, including fields which do not move, bind to the canonical text.
    new=translate(source,dx,dy)
    original_field=translate(source,0,dy)
    if dx:shift_field(out,original_field,raw,mask,dx=dx)
    else:out.paste(raw,new[:2],mask.filter(ImageFilter.MaxFilter(3)))
    pts=Image.new('RGB',raw.size)
    pts.paste(raw,(0,0),mask)
    compare=Image.new('RGB',raw.size)
    compare.paste(out.crop(new),(0,0),mask)
    require(pixels(pts)==pixels(compare),name,'changed strokes')
    return dict(role=name,text=text,src=key,dst=target,window=source,cutoff=level,
                light=reverse,ink=pixels(pts),count=mask.histogram()[-1],mask=pixels(mask))

def checkroles(src,out,records):
    for v in records:
        l,t,r,b=v['window']; a,y,_,_=v['src']; x,Y,_,_=v['dst']
        f=src.crop((l,t,r,b))
        m=f.getchannel('R').point(lambda z:255 if (z>v['cutoff'] if v['light'] else z<v['cutoff']) else 0)
        ink=Image.new('RGB',f.size)
        ink.paste(out.crop(translate((l,t,r,b),x-a,Y-y)),(0,0),m)
        require(pixels(ink)==v['ink'] and pixels(m)==v['mask'],v['role'],'lost ink')

def fit_roles(positions):
    """Exact half-open rectangles, including unmodified punctuation."""
    for i,a in enumerate(positions):
        l,t,r,b=a['dst']
        for z in positions[i+1:]:
            x,y,u,v=z['dst']
            if min(u,r)>max(x,l):
                require(min(v,b)<=max(y,t),'overlap',a['role'],z['role'],a['dst'],z['dst'])

def draw_raw(im,box,scale,x,y):
    # Enlarge with one common factor in x and y. The whole sample contains a
    # margin of the *same* surrounding material, so antialiasing is preserved.
    a,b,r,d=box
    require(scale>=1 and a>=6 and b>=6 and r+6<=im.width and d+6<=im.height)
    w=(r-a)*scale;h=(d-b)*scale
    dx,dy=floor(x)-3,floor(y)-3
    raw=im.crop((a-6,b-6,r+6,d+6))
    rgba=raw.transform((ceil(x+w)-dx+3,ceil(y+h)-dy+3),Image.Transform.AFFINE,
         (1/scale,0,6+(dx-x)/scale,0,1/scale,6+(dy-y)/scale),resample=Image.Resampling.BICUBIC)
    return dx,dy,rgba

