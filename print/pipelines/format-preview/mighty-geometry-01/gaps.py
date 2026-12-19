"""Compare both axes and the strip of white space between successive roles."""
from compose import *

def distance(z,fn):
    p={f['role']:fn(f['dst']) for f in z['fields']}
    q={k:fn(f['src']) for k,f in orig.items()}
    rows=[fn(b) for b in z['lines']]
    wide=z['name']=='wide'
    scale=fn is trimbox
    trace={}
    def check(tag,actual,floor):
        require(actual>=floor,tag,actual,floor,fn.__name__)
        trace[tag]=[actual,floor]
    def sep(a,b,axis=1):
        return b[axis]-a[axis+2]
    def gap(a,b):
        return sep(q[a],q[b])
    def across(a,b):return sep(p[a],p[b],0)
    def below(a,b):return sep(p[a],p[b])
    def group(prefix):
        boxes=[b for k,b in p.items() if k.startswith(prefix+'-')]
        return [min(a[0] for a in boxes),min(a[1] for a in boxes),
                max(a[2] for a in boxes),max(a[3] for a in boxes)]
    check('play leading',min(sep(x,y) for x,y in pairwise(rows)),3 if scale else 6)
    check('play words',min(sep(fn(a['placed']),fn(b['placed']),0)
          for ln in z['tiles'][1:] for a,b in pairwise(ln)),5 if scale else 8)
    check('heading to trivia',below('notes-heading','trivia'),gap('notes-heading','trivia'))
    for v,l in [('ot','left'),('nt','right')]:
        ref=v+'-reference';head=v+'-heading'
        check(v+' heading to address',across(head,ref),gap(head,v))
        check(v+' heading to quote',min(below(head,v+'-1'),below(ref,v+'-1')),gap(head,v))
        check(v+' quote leading',below(v+'-1',v+'-2'),3 if scale else 4)
        h=l+'-heading';s=l+'-script';u=l+'-translit';r=l+'-refs'
        check(l+' quote to language',sep(group(v),group(l)),gap('nt','left-heading'))
        check(l+' script to label',across(h,s),gap(h,s))
        check(l+' script to reading',across(u,s),gap(s,u))
        check(l+' label to reading',below(h,u),gap(s,u))
        check(l+' reference',min(below(s,r),below(u,r)),gap(u,r))
    check('OT wrap join',across('ot-2','ot-3'),4 if scale else 7)
    if wide:
        check('play to facts',sep(rows[-1],p['notes-heading']),15 if scale else 22)
        check('facts to verses',min(below('trivia',t+'-heading') for t in ['ot','nt']),gap('ot','nt-heading'))
        check('parallel verses',sep(group('ot'),group('nt'),0),gap('ot','nt-heading'))
        check('parallel notes',sep(group('left'),group('right'),0),gap('ot','nt-heading'))
        check('foot',fn([0,1429,1,1430])[1]-group('left')[3],5 if scale else 7)
    else:
        check('study columns',min(box[0] for name,box in p.items() if name not in ('trivia','notes-heading'))
              -max(r[2] for r in rows),15 if scale else 22)
        check('between chapters',sep(group('left'),group('nt')),gap('ot','nt-heading'))
        check('references to facts',below('right-refs','notes-heading'),gap('right-refs','notes-heading'))
        check('play to facts',sep(rows[-1],p['notes-heading']),15 if scale else 22)
    return trace
def verse_source(z,p):
    # Every core assigned once. A cut through a joined stroke fails, even
    # when the overall pixel count and encoded text are both correct.
    fields=[f for f in z['fields'] if f['role'].startswith(p+'-') and f['role']!=p+'-heading']
    require(' '.join(f['text'] for f in fields)==card[p.upper()+'_VERSE_LINE'])
    maskset=set()
    for f in fields:
        require(f['cutoff']==145)
        own={pt for bb,pts in components(im,f['window'],145) for pt in pts}
        require(len(own)==f['count'] and not maskset.intersection(own))
        maskset.update(own)
    regions=list(components(im,orig[p]['window'],145))
    require(maskset=={pt for bb,pts in regions for pt in pts},p,'unowned mark')
    for (x,y,r,b),pts in regions:
        require(sum(i<=x and j<=y and r<=u and b<=v for i,j,u,v in
                    [f['window'] for f in fields])==1,p,'straddled stroke',x,y)
    return len(maskset)
def fact_check(out,trim,z):
    dy=z['dy']
    trivia.verify(selected[K]['facts'],z['fields'][-1]['text'].split(' • '))
    a=im.crop((52,1235,981,1429))
    b=out.crop((52,1235+dy,981,1429+dy))
    require(a.tobytes()==b.tobytes())
    bullets=sorted([bb for bb,pts in components(out,(84,1285+dy,107,1420+dy),120) if len(pts)>30],key=lambda b:b[1])
    require(len(bullets)==3)
    for i,bb in enumerate(bullets):
        require(trim.crop(trimbox(bb)).getchannel('R').getextrema()[0]<115)
        for y in (bb[1]+3,bb[1]+26):
            require(sum(trim.crop(trimbox((110,y-2,952,y+3))).getchannel('R').histogram()[:120])>25)
    return bullets
if __name__=='__main__':
    for name,dy in [('wide',-318),('column',0)]:
        out,trim,z=build(name,dy)
        print(name,[verse_source(z,p) for p in ['ot','nt']],fact_check(out,trim,z))
        for fn in [list,trimbox]: print(distance(z,fn))
