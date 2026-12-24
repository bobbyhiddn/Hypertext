"""A single flattened master with measured rows of blank space moved to ABILITY."""
from ink import *

def paper(img,marks):
    # Reconstruct only the parchment occluded by the old ability strokes.
    # Blur *unmarked* samples in each neighbourhood, normalized for coverage.
    # This doesn't sample the template, touch illustration pixels or draw ink.
    x0,y0,x1,y1=76,651,961,770
    band=img.crop((x0,y0,x1,y1))
    stencil=Image.new('L',band.size)
    for _,pts,_ in marks:
        for x,y in pts:
            require(x0<=x<x1 and y0<=y<y1)
            stencil.putpixel((x-x0,y-y0),255)
    mask=stencil.filter(ImageFilter.MaxFilter(3))
    free=ImageOps.invert(mask)
    samples=Image.new('RGB',band.size)
    samples.paste(band,(0,0),free)
    accum=[]
    for r in (5,10,17,26,39,56):
        blur=ImageFilter.BoxBlur(r)
        accum.append((samples.filter(blur).load(),free.filter(blur).load()))
    p=band.load()
    for i,x in enumerate(mask.tobytes()):
        if not x:continue
        q=i%band.width,i//band.width
        for values,dens in accum:
            if dens[q]>=48:break
        require(dens[q]>=30,'no reliable background',q)
        p[q]=tuple(min(255,round(c*255/dens[q])) for c in values[q])
    # Remove sharpening halos left near displaced letters. Extend the
    # transition only through adjacent blank paper, never through the bevel.
    soft=band.filter(ImageFilter.GaussianBlur(3.6))
    matte=stencil.filter(ImageFilter.MaxFilter(13)).filter(ImageFilter.GaussianBlur(2.4))
    band=Image.composite(soft,band,matte)
    # Echo clean *paper* from this band under the displaced heading.
    cap=img.crop((236,653,409,685)).transpose(Image.Transpose.FLIP_LEFT_RIGHT)
    require(cap.getchannel('R').getextrema()[0]>123,'empty heading background required')
    f=Image.new('L',cap.size)
    f.paste(255,(5,1,168,31))
    band.paste(cap,(432-x0,653-y0),f.filter(ImageFilter.GaussianBlur(2)))
    blank=img.copy()
    blank.paste(band,(x0,y0))
    return blank

def row_map(cuts,need,left):
    omit=set()
    for tag,a,b,cols in cuts:
        if tag=='languages' and left!=(cols[0][0]<497):continue
        require(625<=a<b<=1458 and (b<=645 or a>=780),'bad cut',a,b)
        require(not set(range(a,b))&omit,'double cut')
        omit.update(range(a,b))
    require(len(omit)==need,'vertical cost',len(omit),need)
    # Preserve both curved corners and extend the straight part between them.
    up=[i for i in range(678) if i not in omit]
    mid=[None]*(69+need)
    down=[i for i in range(747,1536) if i not in omit]
    return up+mid+down

def rows(mapping):
    spans=[]; i=0
    while i<len(mapping):
        j=i+1;v=mapping[i]
        while j<len(mapping) and mapping[j]==(None if v is None else v+j-i):j+=1
        if i!=v:spans.append((i,j,v))
        i=j
    return spans

def reflow(img,plan,groups):
    need=plan['need'];cuts=plan['reclaim']
    for tag,a,b,cols in cuts:
        for x,X in cols:
            require(img.crop((x,a,X,b)).convert('L').getextrema()[0]>=141,'lost ink',tag,a,b)
    blank=paper(img,groups)
    out=blank.copy()
    trace=[]
    for l,r in [(43,519),(519,993)]:
        mapping=row_map(cuts,need,l==43)
        require(len(mapping)==1536)
        for y,end,start in rows(mapping):
            if start is None:
                tile=blank.crop((l,678,r,747)).resize((r-l,end-y),Image.Resampling.BICUBIC)
            else:
                tile=blank.crop((l,start,r,start+end-y))
            out.paste(tile,(l,y))
            trace.append((l,r,y,end,start))
    # Carry each complete corner and junction with its horizontal rule.
    # At these columns the only removable space is mid-rail. The two
    # language columns rejoin at the *same* y before each junction.
    for tag,l,r,mid in [('OT',43,80,847),('OT',956,993,847),
          ('NT',43,80,979),('NT',956,993,979),
          ('languages',43,83,1130),('languages',494,537,1130),
          ('languages',961,993,1130)]:
        oldmap=row_map(cuts,need,l<519)
        alt=[];drop=0
        for t,a,b,cols in cuts:
            if t!=tag:alt.append([t,a,b,cols]);continue
            if t=='languages' and cols[0][0]>497:continue
            drop+=b-a
        lo=mid-drop//2
        alt.append(['straight',lo,lo+drop,[]])
        newmap=row_map(alt,need,l<519)
        start=next((i for i,(a,b) in enumerate(zip(oldmap,newmap)) if a!=b),None)
        if start is None:continue
        stop=max(i for i,(a,b) in enumerate(zip(oldmap,newmap)) if a!=b)+1
        for i in range(start,stop):
            y=newmap[i]
            out.paste(img.crop((l,y,r,y+1)),(l,i))
        trace.append((tag,l,r,lo,drop,start,stop))
    # Feather the stationary strip of blank paper outside the inner rails only.
    ramp=Image.new('L',out.size,255)
    for i in range(7):
        for x in (43+i,992-i):ramp.paste(round(255*i/7),(x,0,x+1,1536))
    out=Image.composite(out,img,ramp)
    return out,trace

def print_fit(im):
    from importlib.util import spec_from_file_location,module_from_spec
    spec=spec_from_file_location('september_frame',R/'package/hypertext/tgc/processor.py')
    tgc=module_from_spec(spec);spec.loader.exec_module(tgc)
    return tgc.frame_fit(im)

