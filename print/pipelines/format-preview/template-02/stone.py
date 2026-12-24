"""Use only verified blank bands between intact STONE runs."""
from ink import *
from fields import *
def stone():
    k='w008'; im=master(k)
    c=read((R/edition[k]['source']).parents[1]/'card.json')['content']
    rects=[(80,690,605,725),(605,690,960,725),(81,726,343,762),(343,726,958,762)]
    words=['Look at the bottom three cards of the Tower.', 'Add one of those cards that is',
           'a NOUN to your hand','and put the other cards on the bottom of the Tower.']
    require(' '.join(words)==c['ABILITY_TEXT'])
    cc=carriers(im,(80,690,960,762))
    hc=carriers(im,(410,654,622,685))
    head=phrase(hc,[(i,0,0) for i in range(len(hc))])
    units=[]
    groups=[]
    for j,((l,t,r,b),label) in enumerate(zip(rects,words)):
        refs=[(i,0,0) for i,((x,y,u,v),p,f) in enumerate(cc) if l<=x<u<=r and t<=y<v<=b]
        groups.extend(i for i,*_ in refs)
        obj=phrase(cc,refs)
        obj.update(token=label,id=j,base=722 if j<2 else 754)
        units.append(obj)
    require(sorted(groups)==list(range(len(cc))),'lost STONE component')
    return im,head,units,[],cc,hc

def stone_plan(p,k,g,v):
    scale=(100+g)/100
    # Choose wider margins than the original measurement allowed.
    if v!='C':
        for a in p['reclaim']:
            if a[0]=='NT':
                inc=6 if a[1]>1000 else 4
                a[2]+=inc
                p['need']+=inc;p['area'][1]+=inc
    return p

def stone_positions(h,ts,g,p,v):
    top,bottom=p['area'];s=1+g/100
    inline=v=='C'
    lines=[[ts[0]],[ts[1],ts[2]],[ts[3]]]
    if inline:lines[0].insert(0,dict(h,base=h['b'][3]))
    w=(h['b'][2]-h['b'][0])*s
    x=94 if v=='B' else 518-w/2
    result=[] if inline else [[(h,x,top+4)]]
    first=top+(8 if inline else 4+(h['b'][3]-h['b'][1])*s+6)+max(t['base']-t['b'][1] for t in lines[0])*s
    last=bottom-(7 if inline else 4)-max(t['b'][3]-t['base'] for t in lines[-1])*s
    for j,line in enumerate(lines):
        gap=22 if j==0 else 10
        width=sum(q['b'][2]-q['b'][0] for q in line)*s+gap*(len(line)-1)
        x=94 if v=='B' else 518-width/2
        base=first+(last-first)*j/2
        placed=[]
        for q in line:
            placed.append((q,x,base+(q['b'][1]-q['base'])*s))
            x+=s*(q['b'][2]-q['b'][0])+gap
        result.append(placed)
    return result

def stone_verse(im,out,dy,c,margin):
    # The raster repeats "they" on adjacent lines. The recipe and snippet
    # agree. Keep the FIRST line intact and start line two at the clear gap
    # before "for morter". All surviving lettering is native, at 1:1.
    copy=c['OT_VERSE_LINE'].split(' for morter')
    require(len(copy)==2 and copy[0].endswith('slime had they') and copy[1]=='”')
    require(im.crop((473,864,480,897)).getchannel('R').getextrema()[0]>138)
    upper=role(im,out,'ot-1',copy[0],[84,827,951,863],dy=dy,other_x=margin)
    # Clear only the footprint of the original second line with nearby
    # parchment and return its retained final phrase, intact.
    patch=im.crop((159,863,386,899)).transpose(Image.Transpose.FLIP_LEFT_RIGHT)
    require(rect_of(patch,130) is None)
    old=(406,863+dy,633,899+dy)
    cover=im.crop((406,863,633,899)).getchannel('R').point(lambda c:255 if c<190 else 0)
    opaque=cover.filter(ImageFilter.MaxFilter(7))
    soft=ImageChops.lighter(cover,opaque.filter(ImageFilter.GaussianBlur(1.25)))
    out.paste(patch,old[:2],soft)
    lower=role(im,out,'ot-2','for morter”',[477,863,626,899],dx=(margin or 447)-480,dy=dy)
    require(upper['text']+' '+lower['text']==c['OT_VERSE_LINE'])
    return [upper,lower]

