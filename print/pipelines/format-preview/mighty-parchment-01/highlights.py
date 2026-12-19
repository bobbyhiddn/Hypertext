"""Reproduce the paper highlights immediately around original ink at 1:1 and trim."""
from paper_stock import *
from functools import lru_cache
def change_mask():
    delta=ImageChops.difference(previous,old_canvas('column',0))
    return ImageChops.multiply(delta.getchannel('R').point(lambda v:255 if v>32 else 0),
                              previous.getchannel('R').point(lambda v:255 if v<154 else 0))
def roles():
    for i,b in enumerate(base['lines']):
        yield 'play'+str(i),b,(452,657,584,683) if not i else (90,689,948,771)
    for f in base['fields'][:-2]:
        yield f['role'],f['dst'],f['src']
def patches():
    ink=change_mask()
    for tag,b,src in roles():
        l,t,r,d=b
        window=(l-12,t-12,r+12,d+12)
        shape=Image.new('L',(r-l+24,d-t+24))
        shape.paste(ink.crop(b),(12,12))
        require(shape.getbbox() is not None,tag)
        shape=shape.filter(ImageFilter.MaxFilter(9)).filter(ImageFilter.GaussianBlur(2.9))
        yield tag,b,src,window,shape
def contrast(out,trim,b,src):
    return [[c.strength(a.crop(f(src))),c.strength(o.crop(f(b)))]
            for a,o,f in [(im,out,list),(c.old,trim,c.trimbox)]]
def light(paper,parts,levels):
    # Preserve warm hues in the low and middle tones. The highlight rolls off
    # around the strokes instead of filling their bounding rectangles.
    mask=Image.new('L',im.size)
    for tag,b,src,win,shape in parts:
        v=levels[tag]
        alpha=shape.point(lambda x:round(x*v/100))
        mask.paste(ImageChops.lighter(mask.crop(win),alpha),win)
    shade=paper.getchannel('R').point(lambda x:min(255,max(0,round((x-197)*12))))
    mask=ImageChops.multiply(mask,shade)
    warm=Image.merge('RGB',tuple(ch.point(lambda v:min(255,v+delta))
            for ch,delta in zip(paper.split(),(36,58,80))))
    out=paper.copy()
    out.paste(Image.composite(warm,paper,mask).crop(zone),zone)
    return out
def prepare():
    p=framed()
    parts=list(patches())
    levels={tag:0 for tag,*_ in parts}
    for step in range(12):
        bg=light(p,parts,levels)
        out=bg.copy()
        c.draw(out,c.position('column',20),20)
        c.study('column',out,0)
        trim=c.cropprint(c.print_fit(out))
        diff={}
        for tag,b,src,win,shape in parts:
            scores=contrast(out,trim,b,src)
            miss=max(a-y for a,y in scores)
            if miss>0:diff[tag]=miss
        if not diff:break
        for tag,miss in diff.items():
            levels[tag]=min(100,levels[tag]+max(3,round(2.1*miss)))
    print('levels',levels,'deficits',diff)
    return bg,levels,diff
def make():
    bg,levels,diff=prepare()
    def canvas(name,dy):
        require(name=='column' and dy==0)
        return bg.copy()
    compose.canvas=verify.canvas=canvas
    out,trim,z=c.build('column',0)
    return bg,out,trim,z,levels,diff
if __name__=='__main__':
    bg,out,trim,z,levels,diff=make()
    trim.save(ROOT/'contrast.png',dpi=(300,300))
    print('difference',ImageChops.difference(previous,out).getbbox(),ImageChops.difference(previous_trim,trim).getbbox())
    print('issues',c.issues(z['checks']))
    print('area means', [ImageStat.Stat(bg.crop(b)).mean for b in [(98,734,465,1164),(535,669,939,903),(535,971,939,1215)]])
    if not diff:print('audited',c.audit_face(out,trim,z)['edits'])

