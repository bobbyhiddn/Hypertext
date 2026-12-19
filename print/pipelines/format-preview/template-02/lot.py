"""PENTATEUCH. Original marks, measured diagram and independently placed reward lines."""
from fields import *
from frame import print_fit

def text_asset(im,canvas,box,x,y,scale,light,role,label):
    a,b,r,d=box
    dx,dy,sample=draw_raw(im,box,scale,x,y)
    # Preserve original subpixel edges. Limit to support of this word.
    src=im.crop((a-2,b-2,r+2,d+2))
    m=src.getchannel('R').point(lambda z:255 if (z>115 if light else z<152) else 0)
    core=m.getbbox()
    require(core and core[0]>=1 and core[1]>=1 and core[2]<src.width and core[3]<src.height,'asset edge',role,box,core)
    stencil=m.filter(ImageFilter.MaxFilter(3))
    stencil=stencil.transform(sample.size,Image.Transform.AFFINE,
             (1/scale,0,2+(dx-x)/scale,0,1/scale,2+(dy-y)/scale),resample=Image.Resampling.BICUBIC)
    canvas.paste(sample,(dx,dy),stencil)
    cut=sample.getchannel('R').point(lambda z:255 if (z>130 if light else z<136) else 0)
    ink=ImageChops.multiply(cut,stencil).getbbox()
    require(ink and ink[0]>0 and ink[1]>0 and ink[2]<sample.width and ink[3]<sample.height,'clip',role)
    return dict(role=role,text=label,src=box,dst=translate(ink,dx,dy),scale=scale,ink=pixels(src))

def ribbon(im,out,g,v,measure,rec):
    o=measure['observations'];m=measure['measurements']
    rules=rec['rules'];s=1+g/100
    # Take the additional span from the folds alone. Move the vertical gold
    # rails intact and keep the full horizontal footprint and outline.
    grow=30 if g==15 else 48
    blank=im.copy()
    # Use the original unlettered strips of navy. The gradient is horizontal
    # across the ribbon. The folds and the surface are independent of ink.
    strip=im.crop((141,314,156,467)).resize((753,153),Image.Resampling.BICUBIC)
    other=im.crop((873,314,888,467)).resize(strip.size,Image.Resampling.BICUBIC)
    grad=Image.linear_gradient('L').rotate(90).resize(strip.size)
    center=Image.composite(other,strip,grad)
    matte=Image.new('L',strip.size)
    matte.paste(255,(15,13,738,148))
    matte=matte.filter(ImageFilter.GaussianBlur(3))
    blank.paste(center,(138,314),matte)
    cuts=[(47,47),(52,52),(124,124-grow),(147,147-grow),
          (883,883+grow),(906,906+grow),(978,978),(984,984)]
    for (a,l),(b,r) in zip(cuts,cuts[1:]):
        part=blank.crop((a,273,b,550))
        if part.width!=r-l:part=part.resize((r-l,277),Image.Resampling.LANCZOS)
        # Keep the paper beyond the old shadow registered at the edges.
        feather=Image.new('L',part.size,255)
        for u in range(12):
            for y in (u,276-u):
                feather.paste(round(255*u/12),(0,y,part.width,y+1))
        out.paste(part,(l,273),feather)
    rewards=o['rewards'];first=[q['box'] for q in rewards['first']]
    second=rewards['second']['box']
    require(first==[[164,340,409,382],[424,340,610,382],[629,340,656,382],[673,340,866,382]])
    require(second==[216,407,812,450])
    labels=['CHAPTER','VALUE:',str(rules['chapter_value']),'POINTS']
    portion='PORTION VALUE: %d/%d LETTERS'%(rules['visitor_letters'],rules['owner_letters'])
    require(' '.join(labels)=='CHAPTER VALUE: 8 POINTS' and portion=='PORTION VALUE: 1/2 LETTERS')
    gap=10 if v=='C' else 12
    w=sum(r-l for l,t,r,b in first)*s+3*gap
    x=515-w/2
    offset={'A':0,'B':-3,'C':-10}[v]
    start=x+offset; x=start
    y=390-(85*s+18)/2
    roles=[]
    for j,box in enumerate(first):
        roles.append(text_asset(im,out,box,x,y,s,True,'chapter-'+str(j),labels[j]))
        x+=s*(box[2]-box[0])+gap
    if v=='A':p=515-(second[2]-second[0])*s/2
    elif v=='B':p=start
    else:p=roles[2]['dst'][0]-s*(567-216)
    roles.append(text_asset(im,out,second,p,y+42*s+18,s,True,'portion',portion))
    for z in roles:
        a,b,r,d=z['dst']
        require(a>=135-grow+9 and r<=895+grow-9 and b>=311 and d<=467,'ribbon clearance',v,z)
    fit_roles(roles)
    return roles

def diagram(im,out,k,g,meas):
    obs=meas['observations'];m=meas['measurements']
    r=edition[k]['rules']
    require(m['slots']==r['cards']==5 and not obs['missing_after'] and len(obs['plus'])==4)
    require(r['composition']==['NOUN','VERB','ADJECTIVE','NAME','TITLE'])
    require(m['center_x']==m['origin_x'] and m['move_y']==0,'unsupported diagram')
    row=read(F/'whole-face-01/lots.json')[k][str(g)]['row']
    labels=row['source_labels']
    require(len(labels)==5 and all(labels))
    bounds=(110,824,926,870)
    mask=im.crop(bounds).getchannel('R').point(lambda v:255 if v<158 else 0)
    erase(out,bounds,mask)
    roles=[];s=1+g/100
    for i,(label,box,x) in enumerate(zip(r['composition'],labels,m['center_x'],strict=True)):
        roles.append(text_asset(im,out,box,x-s*(box[2]-box[0])/2,
            847+s*(box[1]-851),s,False,'slot-'+str(i+1),label))
        if i<4:
            b=obs['plus'][i]
            X=round(m['sign_x'][i]-(b[2]-b[0])/2)
            roles.append(text_asset(im,out,b,X,b[1],1,False,'plus-'+str(i+1),'+'))
    for z in roles:
        a,b,r,d=z['dst']
        require(b-823>=4 and 871-d>=4,'vertical slot gap',z)
    for prev,nxt in zip(roles,roles[1:]):
        require(nxt['dst'][0]-prev['dst'][2]>=8,'sign clearance')
    require(im.crop((102,752,931,824)).tobytes()==out.crop((102,752,931,824)).tobytes())
    require(im.crop((102,870,931,912)).tobytes()==out.crop((102,870,931,912)).tobytes())
    return roles

def original_marks(im,area,axes):
    from ink import carriers,phrase
    groups=carriers(im,area, )
    assign=[[] for _ in axes]
    for j,(bounds,pts,soft) in enumerate(groups):
        x,y,r,b=bounds
        if x<121 and y>=1393 or r>=908 and y>=1393:continue # carved corners
        if len(pts)<3 and (x<121 or r>=905):continue
        choice=min(range(len(axes)),key=lambda i:abs((y+b)/2-axes[i]))
        require(y>=axes[choice]-27 and b<=axes[choice]+28,'unassigned ink',bounds)
        assign[choice].append((j,0,0))
    return [phrase(groups,group) for group in assign]

def context_panel(im,out,v,copy):
    # Recover the full five-line paragraph and both verse lines from the
    # same card. C gives the context extra leading by drawing on the gap.
    from ink import plot
    verse=['The law of the LORD is perfect,','reviving the soul. - Psalm 19:7']
    para=['The Pentateuch establishes the covenantal',
        "framework and primeval history, including Babel's",
        'judgment. These five books define the tension',
        'between human hubris and divine Law, setting the',
        "stage for Abraham's redemptive election."]
    require(' '.join(verse)==copy['verse'] and ' '.join(para)==copy['context'],'copy drift')
    fields=[]
    # B aligns the verse with the left reward margin.
    dx=0 if v!='B' else -132
    if dx:
        # Feather through real, unlettered parchment around both lines.
        paper=im.crop((796,553,936,666)).transpose(Image.Transpose.FLIP_LEFT_RIGHT)
        patch=paper.resize((216,113),Image.Resampling.BICUBIC)
        matte=Image.new('L',patch.size)
        matte.paste(255,(13,5,199,106))
        out.paste(patch,(602,553),matte.filter(ImageFilter.GaussianBlur(3.5)))
        piece=im.crop((219,552,812,666))
        stencil=Image.new('L',piece.size)
        stencil.paste(255,(23,7,570,106))
        soft=stencil.filter(ImageFilter.GaussianBlur(4.0))
        solid=piece.getchannel('R').point(lambda q:255 if q<170 else 0)
        out.paste(piece,(219+dx,552),ImageChops.lighter(soft,solid))
    for i,rect in enumerate([[246,558,786,609],[246,609,786,658]]):
        raw=im.crop(rect)
        m=raw.getchannel('R').point(lambda c:255 if c<140 else 0)
        src=translate(m.getbbox(),rect[0],rect[1])
        dest=translate(src,dx,0)
        srcink=im.crop(src)
        eye=srcink.getchannel('R').point(lambda z:255 if z<150 else 0)
        require(ImageChops.multiply(ImageChops.difference(srcink,out.crop(dest)).convert('L'),eye).getbbox() is None,'verse')
        fields.append(dict(role='verse-'+str(i+1),text=verse[i],src=src,dst=dest,ink=pixels(im.crop(src))))
    lift={'A':0,'B':34,'C':58}[v]
    area=(111,1208,919,1410)
    tiles=original_marks(im,area,[1230,1269,1307,1346,1384])
    if lift:
        topbar=im.crop((44,1092,988,1210))
        matte=Image.new('L',topbar.size,255)
        for j in range(12):matte.paste(j*22,(0,j,944,j+1))
        out.paste(topbar,(44,1092-lift),matte)
        # Extend the straight rails only. All brackets and scrollwork are
        # transferred intact along with their respective sections.
        cavity=im.crop((44,1210,988,1340)).resize((944,130+lift),Image.Resampling.BICUBIC)
        out.paste(cavity,(44,1210-lift))
        paper=im.crop((108,999,922,1078)).resize((814,201+lift),Image.Resampling.BICUBIC)
        soft=Image.new('L',paper.size,0)
        soft.paste(255,(4,1,811,193+lift))
        soft.paste(255,(90,190+lift,708,201+lift))
        soft=soft.filter(ImageFilter.BoxBlur(2))
        out.paste(paper,(108,1210-lift),soft)
    l,t,r,b=428,1145,604,1186
    dest=(l if v!='B' else 139,t-lift)
    if v=='B':
        out.paste(im.crop((222,t,222+r-l,b)),(l,t-lift))
        out.paste(im.crop((l,t,r,b)),dest)
    box=[436,1151,596,1179]
    rect=translate(box,dest[0]-l,-lift)
    require(pixels(im.crop(box))==pixels(out.crop(rect)))
    fields.append(dict(role='context-heading',text='CONTEXT',src=box,dst=rect,ink=pixels(im.crop(box))))
    for i,(line,tile) in enumerate(zip(para,tiles,strict=True)):
        a,b,r,d=tile['b']
        # Preserve each complete line, including descenders overlapping the
        # neighbouring line's vertical extent. A keeps the original seats.
        dx=115-a if v=='B' else 0
        dy=round(-lift*(1-i/4))+(2-i*2 if lift else 0)
        if lift:
            patch=tile['tile'];alpha=patch.getchannel('A')
            # Use native RGB for all core samples at 1:1.
            raw=im.crop((a-5,b-5,r+5,d+5))
            out.paste(raw,(a+dx-5,b+dy-5),alpha.point(lambda q:255 if q>=70 else min(255,q*4)))
        fields.append(dict(role='context-'+str(i+1),text=line,src=[a,b,r,d],dst=translate([a,b,r,d],dx,dy),ink=tile['digest']))
    return fields

def build_lot(k,g,v):
    require(k=='l002' and g in (15,20) and v in ('A','B','C'))
    im=master(k)
    out=im.copy()
    m=read(F/'whole-face-03/run-03'/(k+'-'+str(g))/'limits.json')
    require(m['source_sha256']==edition[k]['source_sha256'] and m['gain']==g)
    roles=ribbon(im,out,g,v,m,edition[k])
    diag=diagram(im,out,k,g,m)
    text=context_panel(im,out,v,edition[k]['observed'])
    require(pixels(im.crop((0,0,1024,273)))==pixels(out.crop((0,0,1024,273))))
    return out,dict(fields=roles+diag+text,rules=edition[k]['rules'],corners=m['observations']['shape_checks'])

if __name__=='__main__':
    for g in (15,20):
        for v in 'ABC':
            im,d=build_lot('l002',g,v)
            print(g,v,len(d['fields']),[i['dst'] for i in d['fields'][-5:]])
            im.save('work/l002'+str(g)+v+'.png')
