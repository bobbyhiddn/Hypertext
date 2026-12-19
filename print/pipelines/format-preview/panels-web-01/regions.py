"""Reuse complete sections of the four existing screen illustrations.

Coordinates come from the print placements in native pixels. Small antialias
margins draw the original boundaries. No browser font enters the card.
"""
from assets import *
def sections(k,g,v):
    z=get(k,g,v)
    ops=[]
    def pic(a,t,r,b,x=None,y=None,w=None,h=None):
        if x is None:x=a
        if y is None:y=t
        if w is None:w=r-a
        if h is None:h=b-t
        require(0<=a<r<=1024 and 0<=t<b<=1536 and w>0 and h>0,(a,t,r,b,x,y,w,h))
        ops.append([a,t,r-a,b-t,x,y,w,h])
    def paper(a,t,r,b):
        pic(150,661,414,682,a,t,r-a,b-t)
    def role(f,l=2,u=1):
        a,t,r,b=f['src'];x,y,X,Y=f['dst']
        pic(a-l,t-u,r+l,b+u,x-l,y-u,X-x+2*l,Y-y+2*u)
    fields={f['role']:f for f in z['fields']}
    def shift(r):
        f=fields[r];return f['dst'][1]-f['src'][1]
    if k[0]=='w':
        # Top and bottom rails around the expanded ability field.
        start,end=z['panel'];d=shift('ot-heading')
        pic(47,638,989,678,47,start-16)
        for l,r in ((47,82),(955,989)):
            pic(l,673,r,751,l,start+19,r-l,end-start-30)
        pic(47,747,989,819,47,747+d)
        paper(81,start,956,end)
        # Copy the remapped strips. Keep each language column independent.
        for row in z['divider_rows']:
            if len(row)!=5:continue
            l,r,t,b,s=row
            if s is None or s<780:continue
            pic(l,s,r,s+b-t,l,t)
        for row in z['divider_rows']:
            if len(row)!=7:continue
            tag,l,r,lo,cut,start,stop=row
            # Carry corners and junctions around the translated columns.
            if cut:
                from frame import row_map
                p=plan_for(k,g,v)
                clean=[x for x in p['reclaim'] if x[0]!=tag]
                clean.append(['rail',lo,lo+cut,[]])
                m=row_map(clean,p['need'],l<519)
                i=start
                while i<stop:
                    j=i+1
                    while j<stop and m[j]==m[i]+j-i:j+=1
                    pic(l,m[i],r,m[i]+j-i,l,i);i=j
        # Retain one intact OT line on Stone, omitting the extra 'they'.
        if k=='w008':
            sy=shift('ot-2')
            pic(158,864,385,898,405,863+sy)
            role(fields['ot-2'],1,0)
        if v=='B':
            for tag in ('ot-heading','nt-heading','notes-heading','ot','nt','ot-1','ot-2'):
                if tag not in fields:continue
                f=fields[tag];l,t,r,b=f['src'];dy=shift(tag)
                if l==f['dst'][0]:continue
                pad=1 if tag=='ot-2' else 2
                paper(min(l,409)-3,t+dy-pad,r+3,b+dy+pad)
                role(f,2,1)
        if k!='w003':
            # Leave the last ink line intact. Move the rule into bottom air.
            dy=shift('trivia')
            pic(44,1432,988,1447,44,1436+dy)
            paper(84,1432+dy,952,1436+dy)
        return ops
    grow=30 if g==15 else 48
    cuts=[(47,47),(52,52),(124,124-grow),(147,147-grow),(883,883+grow),(906,906+grow),(978,978),(984,984)]
    for (a,l),(b,r) in zip(cuts,cuts[1:]):pic(a,273,b,550,l,273,r-l,277)
    pic(141,314,155,467,139-grow,314,750+2*grow,153)
    for tag in ['chapter-0','chapter-1','chapter-2','chapter-3','portion']:
        role(fields[tag],3,3)
    pic(151,930,905,980,110,824,816,46)
    for f in z['fields'][5:14]:role(f,2,2)
    if v=='B':
        pic(803,555,931,665,599,555,216,110)
        pic(230,554,792,662,98,554)
    lift=-shift('context-heading')
    if lift:
        pic(44,1092,988,1210,44,1092-lift)
        pic(44,1210,988,1340,44,1210-lift,944,130+lift)
        pic(108,999,922,1078,108,1210-lift,814,202+lift)
        if v=='B':
            pic(222,1145,398,1186,428,1145-lift)
            pic(428,1145,604,1186,139,1145-lift)
        # Text lines overlap in height. Assign source pixels using the
        # original connected-component line masks, through each descender.
        from lot import original_marks
        im=master(k)
        tiles=original_marks(im,(111,1208,919,1410),[1230,1269,1307,1346,1384])
        for i,tile in enumerate(tiles):
            f=fields['context-'+str(i+1)]
            a,t,r,b=f['src'];x,y,X,Y=f['dst']
            require([a,t,r,b]==list(tile['b']))
            lo=[1212,1250,1292,1331,1370][i]
            hi=[1250,1292,1331,1370,1411][i]
            ops.append(['line',i,x-a,y-t,lo,hi])
    return ops
def lines():
    from lot import original_marks
    im=master('l002')
    ts=original_marks(im,(111,1208,919,1410),[1230,1269,1307,1346,1384])
    def edge(tile,top):
        a,t,r,b=tile['b'];alpha=tile['tile'].getchannel('A')
        q=alpha.point(lambda c:255 if c>=96 else 0)
        return [(t-5+p[1],t-5+p[3]) if (p:=q.crop((j+5,0,j+6,q.height)).getbbox()) else (2000,0) for j in range(r-a)]
    cuts=[]
    for i,(left,right) in enumerate(zip(ts,ts[1:])):
        a,b=left['b'][0],right['b'][0]
        e=edge(left,False);f=edge(right,True);target=[1250,1292,1331,1370][i]
        knots=[]
        for x in range(111,919):
            bot=max([e[j][1] for j in range(max(0,x-a-1),min(len(e),x-a+2))] or [0])
            top=min([f[j][0] for j in range(max(0,x-b-1),min(len(f),x-b+2))] or [2000])
            require(bot<=top,'line contact',bot,top,x)
            h=max(bot,min(top,target))
            if not knots or knots[-1][1]!=h:knots.append([x,h])
        cuts.append(knots)
    return cuts
def table(s=.68):
    atlas,tiles,marks=make(s)
    ops={k:[sections(k,g,v) for g in [15,20] for v in 'ABC'] for k in [*tiles,'l002']}
    return atlas,pack([tiles,marks,ops,lines()])
if __name__=='__main__':
    a,d=table();print('positions',len(d),'cuts',list(map(len,lines())))
