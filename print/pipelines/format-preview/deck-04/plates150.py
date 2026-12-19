"""Trace whole connected components. No segmentation through a contact."""
from settings import *
from collections import defaultdict,Counter
from statistics import median
from math import floor,ceil
MASK=150
def carriers(img,rect):
    """Return component bounds, original dark cores and soft fringes.
    Anchor ownership at the ink cores. A fringe belongs to its nearest core.
    Content and locations are all in the input's coordinate system.
    """
    cc=sorted(components(img,rect,MASK))
    red=img.getchannel('R')
    # Pixel area around the panel, with a real border for the filters.
    a,b,r,d=rect
    local=red.crop((a-6,b-6,r+6,d+6)).filter(ImageFilter.MaxFilter(7)).filter(ImageFilter.BoxBlur(1))
    owner={p:i for i,(_,points) in enumerate(cc) for p in points}
    near=dict(owner)
    for step in [1,2]:
        for i,(region,pts) in enumerate(cc):
            for x,y in pts:
                for dx,dy in ([(0,-1),(-1,0),(1,0),(0,1)] if step==1 else
                              [(-1,-1),(1,-1),(-1,1),(1,1)]):
                    q=x+dx,y+dy
                    if q in near:continue
                    if a<=q[0]<r and b<=q[1]<d:
                        near[q]=i
    soft=[{} for c in cc]
    # Local ink color follows this particular stroke, including colored type.
    ground=[]
    for _,q in cc:
        sample=sorted(img.getpixel(z) for z in q)
        ground.append(sample[len(sample)//4])
    for (x,y),i in sorted(near.items()):
        rgb=img.getpixel((x,y))
        z=rgb[0]
        base=max(190,local.getpixel((x-a+6,y-b+6))-4)
        if z>=base:continue
        # Keep the original interior pixels exactly. At a partially covered
        # edge carry the original opacity, without an old paper halo.
        if z<=51:rgba=(*rgb,255)
        else:
            ink=ground[i]
            alpha=min(255,round(255*(base-z)/max(1,base-ink[0])))
            if alpha<=8:continue
            rgba=(*ink,alpha)
        soft[i][(x,y)]=rgba
    return [(reg,pts,soft[i]) for i,(reg,pts) in enumerate(cc)]

def same_role(groups,joins):
    traces=[];removed=set();donors=[]
    lut={tuple(bb):i for i,(bb,c,f) in enumerate(groups)}
    require(len(lut)==len(groups),'duplicate component box')
    for hit,froms in joins:
        ix=lut[tuple(hit)]
        require(ix not in removed,'duplicate contact')
        removed.add(ix)
        target=set(groups[ix][1])
        record={'contact':hit,'matches':[]}
        combined=set()
        for glyph,dest,original,x,y in froms:
            # Do not assign the pixels shared by the two letters. Compare
            # alternative integer translations of intact same-face letters.
            ref=lut[tuple(original)]
            require(ref!=ix and ref not in removed)
            bb,ink,fringe=groups[ref]
            def test(dx,dy):
                mapped={(i+dx,j+dy) for i,j in ink}
                return len(target & mapped)/len(ink),mapped
            dx,dy=x-bb[0],y-bb[1]
            ratio,mp=test(dx,dy)
            combined |= mp
            record['matches'].append(dict(glyph=glyph,token=dest,source=bb,
                offset=[dx,dy],fraction=round(ratio,4),area=len(ink)))
            donors.append((dest,ref,dx,dy))
        record.update(coverage=round(len(target&combined)/len(target),4),
                    overlap=round(2*len(target&combined)/(len(target)+len(combined)),4))
        traces.append(record)
    require(not any(i in removed for _,i,_,_ in donors),'donor has its own contact')
    return removed,donors,traces

def surface(points,fringes):
    b=box(points)
    x,y,r,d=b
    tile=Image.new('RGBA',(r-x+10,d-y+10))
    for (u,v),rgba in fringes.items():
        require(0<=u-x+5<tile.width and 0<=v-y+5<tile.height,'edge loss')
        tile.putpixel((u-x+5,v-y+5),rgba)
    return dict(b=b,tile=tile,size=len(points),digest=pixels(tile))

def phrase(groups,items):
    ink=set();colors={}
    for i,dx,dy in items:
        _,core,fringe=groups[i]
        pts={(x+dx,y+dy) for x,y in core}
        require(not ink & pts,'cores overlap',box(pts))
        ink.update(pts)
        for (x,y),rgba in fringe.items():
            k=(x+dx,y+dy)
            if k not in colors or colors[k][3]<rgba[3]:colors[k]=rgba
    return surface(ink,colors)

def plot(tile,x,y,scale):
    """x and y anchor the upper left of the measured core, not a rounded bitmap."""
    src=tile['tile']
    left,top=floor(x-4*scale),floor(y-4*scale)
    w,h=ceil((src.width-1)*scale),ceil((src.height-1)*scale)
    affine=(1/scale,0,5+(left-x)/scale,0,1/scale,5+(top-y)/scale)
    rgba=src.convert('RGBa').transform((w,h),Image.Transform.AFFINE,affine,
               resample=Image.Resampling.BICUBIC).convert('RGBA')
    alpha=rgba.getchannel('A')
    support=alpha.getbbox()
    require(support and support[0]>0 and support[1]>0 and support[2]<w and support[3]<h,'clipped support',support)
    return left,top,rgba

