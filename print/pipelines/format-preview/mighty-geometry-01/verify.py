"""Proof gates for the on-card artwork, independently of the comparison labels."""
from gaps import *
from copy import deepcopy
def play_check(out,trim,z):
    name=z['name'];g=z['gain']
    require(g==20 and z['contacts']==contacts)
    flat=[w for ln in z['tiles'] for w in ln]
    require([x['index'] for x in flat]==[None,*range(36)])
    require(flat[0]['word']=='ABILITY' and ' '.join(x['word'] for x in flat[1:])==card['ABILITY_TEXT'])
    require(any('with LORE four or more'==' '.join(x['word'] for x in ln) for ln in z['tiles']))
    require(min(z['gaps'])>=4)
    l,t,r,b=SPECS[name]['rect']
    expected=canvas(name,z['dy'])
    guard=Image.new('L',im.size)
    for src,item in zip([title]+words,flat,strict=True):
        require(item['mask']==src['digest'] and item['scale']==1.2)
        x,y,layer=plot(src,*item['xy'],1.2)
        alpha=layer.getchannel('A')
        support=alpha.point(lambda v:255 if v>20 else 0)
        xx,yy,rr,bb=translate(support.getbbox(),x,y)
        require(l+4<=xx<rr<=r-4 and t+4<=yy<bb<=b-4,'play frame',item['word'])
        tile=x,y,x+layer.width,y+layer.height
        require(not ImageChops.multiply(guard.crop(tile),support).getbbox(),'touch',item['word'])
        guard.paste(255,(x,y,x+layer.width,y+layer.height),support)
        expected.paste(layer,(x,y),alpha)
        require(trim.crop(trimbox(item['placed'])).getchannel('R').getextrema()[0]<120,item['word'])
    rect=(l,t,r+1,b+1)
    require(out.crop(rect).tobytes()==expected.crop(rect).tobytes(),name,'edited ability')
    trace=[]
    for i,box in enumerate(z['lines']):
        oldbox=(452,657,584,683) if i==0 else (90,689,948,771)
        for fn,start,end in [(list,im,out),(trimbox,old,trim)]:
            a=strength(start.crop(fn(oldbox)));b=strength(end.crop(fn(box)))
            require(a<=b,'play contrast',i,a,b)
            trace.append([a,b])
    return trace
def audit_face(out,trim,z):
    require(out.size==(1024,1536) and trim.size==old.size==(750,1050))
    require(z['source']==row and z['dy']==dict(wide=-318,column=0)[z['name']])
    native=list(ImageChops.difference(out,im).getbbox())
    press=list(ImageChops.difference(trim,old).getbbox())
    for change,scope in [(native,(52,635,981,1429)),(press,(62,431,695,974))]:
        require(all(a>=b for a,b in zip(change[:2],scope[:2])) and
                all(a<=b for a,b in zip(change[2:],scope[2:])),change)
    require(trim.tobytes()==cropprint(print_fit(out)).tobytes())
    f=z['fields']; require(len(f)==len({v['role'] for v in f})==19)
    for field in f:
        k=field['role']
        if k in orig:
            require(all(field[prop]==orig[k][prop] for prop in ['text','mask','ink','src','window']),k)
        x,y,r,b=field['dst'];require(69<=x<r<=966 and 643<=y<b<=1423,k,'bounds')
    require([measure(im,old,out,trim,v) for v in f]==z['checks'] and not issues(z['checks']))
    checkroles(im,out,f)
    fit_roles(f+[{'role':'play','dst':SPECS[z['name']]['rect']}])
    stats=dict(play=play_check(out,trim,z),verse=[verse_source(z,p) for p in ['ot','nt']],
               facts=fact_check(out,trim,z),edits=[native,press],
               nativeSpacing=distance(z,list),printSpacing=distance(z,trimbox))
    require(pixels(out)==z['native'] and pixels(trim)==z['trim'])
    return stats
def negatives(out,trim,z):
    entries=[]
    for fault in ('copy','accent','end reference','trivia','gap','play','art','trim'):
        a=out.copy();b=trim.copy();q=deepcopy(z)
        xy=lambda tag:next(v['dst'] for v in q['fields'] if v['role']==tag)
        if fault=='copy':q['tiles'][-1][-1]['word']='hand'
        if fault=='accent':
            l,t,r,d=xy('left-script')
            a.paste('white',(l,t,r,t+15))
        if fault=='end reference':
            l,t,r,d=xy('right-refs')
            a.paste('white',(r-18,t,r,d))
        if fault=='trivia':
            x,y,r,d=xy('trivia')
            a.paste('white',(x,d-39,r,d))
        if fault=='gap':xy('right-refs')[1]-=10
        if fault=='play':a.paste('white',tuple(q['tiles'][1][0]['placed']))
        if fault=='art':a.paste('black',(410,385,431,414))
        if fault=='trim':b.paste('white',(250,775,395,812))
        else:b=cropprint(print_fit(a))
        q.update(native=pixels(a),trim=pixels(b))
        try:audit_face(a,b,q)
        except ValueError:entries.append(fault)
        else:raise AssertionError('accepted '+fault)
    return entries
if __name__=='__main__':
    for name,dy in [('wide',-318),('column',0)]:
        a,b,z=build(name,dy)
        print(name,audit_face(a,b,z)['edits'],negatives(a,b,z))
