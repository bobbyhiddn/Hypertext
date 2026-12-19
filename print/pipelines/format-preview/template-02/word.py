"""Complete Word panel. All coordinates refer to the approved 1024 x 1536 master."""
from build import samples,controls,reflow,layout,draw,print_fit
from fields import *
from frame import row_map
from itertools import pairwise,product
from stone import stone,stone_plan,stone_positions,stone_verse

def plan_for(k,g,v):
    p=read(F/'whole-face-02/words.json')[k][str(g)]
    # C returns height to the two verse panels. The language and trivia
    # blocks use recorded advances respecting diacritics and bullets.
    if v=='C':
        for r in p['reclaim']:
            if r[0] in ('OT','NT') and r[2]-r[1]>3:
                spare=min(6,r[2]-r[1]-2)
                r[2]-=spare
                p['need']-=spare
                p['area'][1]-=spare
    return stone_plan(p,k,g,v) if k=="w008" else p

def positions(k,g,v,h,words,p):
    if k=="w008":return stone_positions(h,words,g,p,v)
    if v!='C':
        pos=layout(k,g,h,words,p)
        if v=='A':return pos
        left=min(98,min(row[0][1] for row in pos[1:]))
        return [[(u,x-row[0][1]+left,y) for u,x,y in row] for row in pos]
    top,end=p['area'];scale=1+g/100
    ends=[6,15,28,36] if k=='w003' else [9,22,36,46]
    lines=[words[a:b] for a,b in pairwise([0]+ends)]
    lines[0]=[dict(h,base=h['b'][3])]+lines[0]
    first=top+7+max(u['base']-u['b'][1] for u in lines[0])*scale
    last=end-7-max(u['b'][3]-u['base'] for u in lines[-1])*scale
    pos=[]
    for j,line in enumerate(lines):
        widths=[(u['b'][2]-u['b'][0])*scale for u in line]
        gaps=[23 if j==i==0 else 8*scale for i in range(len(line))]
        x=518-(sum(widths)+sum(gaps[:-1]))/2
        base=first+j*(last-first)/3
        row=[]
        for u,w,space in zip(line,widths,gaps):
            row.append((u,x,base+(u['b'][1]-u['base'])*scale))
            x+=w+space
        pos.append(row)
    return pos

def set_play(out,pos,g,v,plan):
    top,end=plan['area']
    shifts=sorted(product([0,1,-1,2,-2],repeat=len(pos)-2),key=lambda z:sum(map(abs,z)))
    for dy in shifts:
        trial=out.copy()
        rec,gaps,marks=draw(trial,[[(t,x,y+offset) for t,x,y in row] for row,offset in zip(pos,(0,*dy,0))],g)
        if marks[0][1]-top<3 or end-marks[-1][3]<3 or min(gaps)<4:continue
        if v!='C' and gaps[0]<5:continue
        require(all(l>=77 and r<=959 and r-l<=878 for l,t,r,b in marks),'line width',marks)
        return trial,rec,gaps,marks
    raise ValueError('insufficient clearance',g,v,gaps,marks)

def bottom_clearance(k,im,out,dy):
    touch=(141,341) if k=="w004" else (417,607)
    # Two original descenders run into the lower rule. Intact dark cores
    # extend through y=1430. Drop the bottom cap seven rows inside the spare
    # strip above the footer, and retain every source stroke through row 1430.
    left,right=43,993
    sy=1429+dy
    src=im.crop((left,1429,right,1446))
    for x in touch:
        src.paste(im.crop((x+27,1429,x+43,1432)),(x-45,0))
    out.paste(src,(left,sy+7))
    for a,r in [(43,86),(953,993)]:
        out.paste(im.crop((a,1384,r,1429)),(a,1391+dy))
    paper=im.crop((86,1426,953,1429))
    for x in touch:
        paper.paste(im.crop((x+29,1426,x+46,1429)),(x-91,0))
    out.paste(paper.filter(ImageFilter.GaussianBlur(1.3)).resize(
        (867,7),Image.Resampling.BICUBIC),(86,sy))
    for x in touch:
        # Bare gold is well above R=105. Keep the letters' whole dark
        # footprint. Only the two-row intersection needs a local mat.
        for i in range(x-3,x+13):
            for y in (1429,1430):
                rgb=im.getpixel((i,y))
                if rgb[0]<118:out.putpixel((i,y+dy),rgb)
    require(sy+7+src.height<=1458,'footer clearance')

def panels(k,c,im,out,p,v):
    maps=[row_map(p['reclaim'],p['need'],side) for side in (True,False)]
    ops=[]
    def field(name,text,b,ref,x=0,level=126):
        a,t,r,d=b
        mapping=maps[1 if a>=530 else 0]
        dy=mapping.index(ref)-ref
        ops.append(role(im,out,name,text,b,dy=dy,other_x=x,level=level))
        return dy
    margin=88 if v=='B' else 0
    field('ot-heading','OT VERSE',[418,790,614,819],800,margin)
    if k=='w008':ops+=stone_verse(im,out,maps[0].index(837)-837,c,margin)
    elif k=='w004' and v=='B':
        copy=c['OT_VERSE_LINE'].split(' upon ')
        require(len(copy)==2)
        field('ot-1',copy[0],[80,827,956,859],846,margin)
        field('ot-2','upon '+copy[1],[80,863,956,899],885,margin)
    else:field('ot',c['OT_VERSE_LINE'],[80,827,956,899],846,margin)
    field('nt-heading','NT VERSE',[418,921,614,950],936,margin)
    field('nt',c['NT_VERSE_LINE'],[80,962,956,1002],984,margin)
    field('left-heading','HEBREW/ARAMAIC',[123,1049,462,1086],1066)
    field('right-heading','GREEK',[676,1051,818,1082],1066)
    for prefix,key,label,l,r in [('left','HEBREW','OT',87,493),('right','GREEK','NT',537,961)]:
        seam=1146 if k=='w004' and key=='GREEK' else 1152
        field(prefix+'-script',c[key],[l+13,1087,r-9,seam],1117)
        field(prefix+'-translit',c[key+'_TRANSLIT'],[l+20,seam,r-14,1189 if k=='w008' else 1185],1162)
        field(prefix+'-refs',label+' Refs: '+c[label+'_REFS'],[l,1189,r,1219],1200)
    field('notes-heading','TRIVIA',[452,1253,591,1282],1263,margin)
    if k in ('w004','w008'):bottom_clearance(k,im,out,maps[0].index(1399)-1399)
    field('trivia',' • '.join(c['TRIVIA_BULLETS']),[88,1284,963,1431 if k in ('w004','w008') else 1425],1399,level=105)
    fit_roles(ops)
    checkroles(im,out,ops)
    return ops

