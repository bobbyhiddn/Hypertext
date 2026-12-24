"""Re-register the original, masked ink. Plate 03 supplies no interior artwork."""
from place04 import *
from source import D,P,sha,Image,io,json,sys
from PIL import ImageDraw,ImageFilter,ImageChops
import plate03 as old
PAPER='#fffef9'
EDGE='#ad7a38'
RULE='#b68b4f'
WORK=(52,635,981,1233)
def digest(im):return sha(im.tobytes())
def trim(im):return q.c.cropprint(q.c.print_fit(im)).convert('RGB')
def mappable_rows(k,j):
    ids=[t[0] for t in DATA[k][1][j][3:]]
    return [[ids.index(i) for i in row] for row in make(1,k)['lines'][j][3:]]
def source(k):
    z,g,p,w=DATA[k]
    im,bg,layout,rec,fields,meta=old.position(k)
    prev=Image.open(P/f'run01/native/{k}.png').convert('RGB')
    assert im.size==prev.size==(1024,1536) and z['gain']==20
    assert z['card']==q.v.wordcopy(k)
    tiles=[]; offsets=[]
    for (u,x,y),a in zip([u for l in layout for u in l],[u for l in z['ability'] for u in l],strict=True):
        l,t,rgba=old.plot(u,x,y,1.2); mask=rgba.getchannel('A')
        x0,y0,x1,y1=a['placed']
        assert tuple(mask.point(lambda p:255 if p>=95 else 0).getbbox())==(x0-l,y0-t,x1-l,y1-t)
        assert a['word']==u.get('token','ABILITY')
        offsets.append((x-x0,y-y0,u))
        tiles.append((rgba,l-x0,t-y0))
    for (a,f),entry in zip(fields,z['fields'],strict=True):
        assert all(list(f[b])==list(entry[b]) for b in ('src','dst','ids'))
        assert f['text']==entry['text'] and f['role']==entry['role']
        assert q.v.spot(im,prev,a,f['dst'])
        tiles.append((a['raw'],a['bb'][0]-a['b'][0],a['bb'][1]-a['b'][1]))
    assert len(tiles)==len(p)
    for col,j in zip(g[1:3],(1,3)):
        ref,parts,ns,lg=q.verse_parts(k,j)
        for (n,*_),a in zip(col[1:],[ref,*parts],strict=True):
            f=fields[n-len(w)][1]
            assert f['ids']==a['ids'] and list(f['src'])==list(a['b'])
    for j,lang in zip((3,4),('OT','NT')):
        fs=[fields[u[0]-len(w)][1]['text']for u in g[j]]
        # FLOOD's source uses a line break between the second and third references.
        if k=='w090':
            assert len(fs)==6 and mappable_rows(k,j)==[[0,1],[2]]
            assert fs[3]+' '+fs[4]+' • '+fs[5]==lang+' Refs: '+z['card'][lang+'_REFS']
            assert len(z['card'][lang+'_REFS'].split(' • '))==4
        else:
            assert ' '.join(fs[3:])==lang+' Refs: '+z['card'][lang+'_REFS']
        s='HEBREW' if j==3 else 'GREEK'
        assert fs[1:3]==[z['card'][s],z['card'][s+'_TRANSLIT']]
    # Only replace the interior. The originals define the art, three facts and footer.
    base=prev.copy()
    d=ImageDraw.Draw(base)
    d.rectangle((52,635,980,1232),fill='#f9edce')
    d.rectangle((54,636,978,1231),fill=PAPER,outline=EDGE,width=3)
    d.rectangle((58,640,974,1227),outline='#e0c492')
    # Remove any tail of the previous center divider within the bottom frame.
    base.paste(old.h.framed().crop((407,1233,429,1241)),(407,1233))
    for rect in [(0,0,1024,635),(0,1242,1024,1429),(0,1458,1024,1536)]:
        assert im.crop(rect)==base.crop(rect)
    return im,trim(im),base,tiles,offsets,fields
def draw(base,tiles,m):
    out=base.copy(); d=ImageDraw.Draw(out)
    for x,y,r,b in m['rules']:
        d.rectangle((x-1,y-1,r+1,b+1),fill=RULE)
    occ=Image.new('L',out.size);regions=[]
    for (x,y),(a,u,v) in zip(m['coords'],tiles,strict=True):
        mask=a.getchannel('A');box=mask.getbbox()
        l,t=x+u,y+v; rect=(l+box[0],t+box[1],l+box[2],t+box[3])
        assert 59<=rect[0]<rect[2]<=974 and 641<=rect[1]<rect[3]<=1227,(rect,m['tab'])
        alpha=mask.crop(box)
        assert not ImageChops.multiply(occ.crop(rect),alpha).getbbox(),(rect,m['tab'])
        occ.paste(255,rect,alpha);out.paste(a,(l,t),mask);regions.append(rect)
    return out,regions
def verify(s,m):
    k=m['word'];z,g,p,w=DATA[k]
    im,pr,base,tiles,offsets,fields=s
    report,errors=check(m);assert not errors,errors
    out,regions=draw(base,tiles,m)
    tr=trim(out)
    assert tr.size==(750,1050)
    for rect in [(0,0,1024,635),(0,1242,1024,1429),(0,1458,1024,1536)]:
        assert out.crop(rect)==im.crop(rect)
        l,t,r,b=q.c.trimbox(rect);box=(l,t+3,r,b-3)
        assert tr.crop(box)==pr.crop(box)
    f2=[]
    for (a,f),dst in zip(fields,m['boxes'][len(w):],strict=True):
        assert q.v.spot(im,out,a,dst)
        f2.append((a,dict(f,dst=dst)))
    rows=old.contrast(k,im,pr,out,tr,f2)
    placed=[]
    for j,ns in enumerate(m['lines'][0]):
        ln=[]
        for n in ns:
            dx,dy,tile=offsets[n];x,y=m['coords'][n];ln.append((tile,dx+x,dy+y))
        placed.append(ln)
        for tag,ids in [('header',[n for n in ns if n==0]),('text',[n for n in ns if n])]:
            if not ids:continue
            src=z['ability'][0][0]['original'] if tag=='header' else q.v.data['entries'][k]['observation']['body']['box']
            l,t,r,b=zip(*(m['boxes'][n]for n in ids));box=(min(l),min(t),max(r),max(b))
            row=dict(role='a'+str(j)+tag,missed=0)
            for unit,a,b,fn in [('native',im,out,list),('print',pr,tr,q.c.trimbox)]:
                row[unit]=[q.c.strength(a.crop(fn(src))),q.c.strength(b.crop(fn(box)))]
            rows.append(row)
    from marks import marks
    dots=marks(tiles[:len(w)],m["coords"][:len(w)],out,tr)
    return out,tr,dict(layout=m,ink_bounds=regions,clearance=report,contrast=rows,strokes=dots,source=digest(im),
                       mask_sha=[digest(a)for a,_,_ in tiles],native=digest(out),trim=digest(tr),approved=False,paper_test=None)
if __name__=='__main__':
    for k in K:
        s=source(k)
        for i in range(1,11):
            out,tr,z=verify(s,make(i,k));err=q.c.issues(z['contrast'])
            if err: print(k,i,len(err),err[:2])
        print(k,'done',z['strokes'][0])
