"""Translate the study text intact. Only cut verses at the pinned word gaps."""
from paper import *
from audit import issues
def study(name,out,dy):
    fields=[]
    def keep(tag,xmid,y):
        o=orig[tag]; a,t,r,b=o['src']
        dx=xmid-(a+r)//2
        x,y0,u,v=o['window']
        piece=im.crop(o['window'])
        m=piece.getchannel('R').point(lambda z:255 if z<o['cutoff'] else 0)
        edge=piece.getchannel('R').point(lambda z:255 if z<207 else 0)
        support=ImageChops.multiply(m.filter(ImageFilter.MaxFilter(3)),edge)
        out.paste(piece,(x+dx,y0+y-t),support)
        fields.append(dict(o,dst=translate(o['src'],dx,y-t)))
    def quote(prefix,cx,y,lines):
        i=int(prefix=='nt')
        ranges=bounds[K][i]
        texts=copy[K][i]
        size=[bbox(im,q) for q in ranges]
        widths=[r-l for l,t,r,b in size]
        tag=prefix+'-heading'
        width=orig[tag]['src'][2]-orig[tag]['src'][0]
        sep=29
        left=cx-(width+sep+widths[0])//2
        keep(tag,left+width//2,y)
        # Cover the complete original reference, dash and quotation.
        places=[(left+width+sep,y+1),(cx-widths[1]//2,lines[0])]
        if i==0:
            a=cx-(widths[2]+9+widths[3])//2
            places.extend([(a,lines[1]),(a+widths[2]+9,lines[1]+2)])
        else:places.append((cx-widths[2]//2,lines[1]))
        for n,(q,txt,loc) in enumerate(zip(ranges,texts,places,strict=True)):
            suffix='reference' if n==0 else str(n)
            fields.append(put(im,out,q,*loc,txt,prefix+'-'+suffix))
    def language(prefix,cx,top,refy):
        # Original script next to its stacked language name and pronunciation.
        # Keep a continuous register for the two original reference lines.
        left=prefix=='left'
        x=cx-(62 if left else 125)
        keep(prefix+'-heading',x,top)
        keep(prefix+'-translit',x,top+(42 if left else 38))
        keep(prefix+'-script',cx+(162 if left else 79),top+(5 if left else 1))
        keep(prefix+'-refs',cx,refy)
    if name=='wide':
        quote('ot',287,1143,(1182,1220))
        quote('nt',750,1143,(1189,1228))
        language('left',287,1310,1398)
        language('right',750,1313,1398)
    else:
        quote('ot',740,647,(686,724))
        language('left',740,805,890)
        quote('nt',740,949,(995,1033))
        language('right',740,1115,1197)
    for k in ['notes-heading','trivia']:
        fields.append(dict(orig[k],dst=translate(orig[k]['src'],0,dy)))
    checkroles(im,out,fields)
    fit_roles(fields)
    return fields
def build(name,dy,g=20):
    out=canvas(name,dy)
    rec,gaps,lines=draw(out,position(name,g),g)
    fields=study(name,out,dy)
    trim=cropprint(print_fit(out))
    checks=[measure(im,old,out,trim,f) for f in fields]
    return out,trim,dict(name=name,dy=dy,tiles=rec,gaps=gaps,lines=lines,
        fields=fields,checks=checks,contacts=contacts,gain=g,source=row,
        native=pixels(out),trim=pixels(trim),physical=None,approved=False)
if __name__=='__main__':
    for name,dy in [('wide',-315),('column',0)]:
        out,trim,z=build(name,dy)
        print(name,'issues',issues(z['checks']))
        for f,v in zip(z['fields'],z['checks']):
            print(f['role'],f['dst'],trimbox(f['dst']),v['native'],v['print'],v['missed'])
        print('window',ImageChops.difference(old,trim).getbbox())
