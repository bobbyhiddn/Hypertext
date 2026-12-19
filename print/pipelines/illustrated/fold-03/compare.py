"""Compare the issued artwork streams, their six sources and each printed panel."""
from edition import *
import csv,io,copy
from PIL import ImageChops
ICON=(486,755,551,821)
def diffcoords(new,old,bounds):
    require(new.size==old.size)
    x,y,_,_=bounds
    return [(a+x,b+y) for b in range(old.height) for a in range(old.width)
            if old.getpixel((a,b))!=new.getpixel((a,b))]
def compare_old(j,actual,prior,bounds):
    if j==4:
        require(tuple(bounds)==ICON)
        require(diffcoords(actual,prior,bounds)==[(x,758) for x in range(512,518)],j)
    else:
        require(actual.tobytes()==prior.tobytes() and actual.size==prior.size,j)
def artwork(j,t,file,original):
    # Read the extracted XObject. Compute independently without the layout's common().
    ref=read(M/'guide-inputs.json')[j]
    bounds=t['crop']
    k=card(t['card'])
    require(ref['id']==k and ref['crop']==bounds and ref['original']==rgb(original))
    require(rgb(file)==t['sha256'] and file.size==original.size)
    compare_old(j,file,original,bounds)
    ticks={}
    for code,rows in read(M/'cards.json')['cases'].items():
        r,=[e for e in rows if e['id']==k]
        origin=PREVIEW/r['source']
        with Image.open(origin/(r['stem']+'-native.png')) as src:
            full=src.convert('RGB')
        require(full.size==(1024,1536) and rgb(full)==r['native'])
        cut=full.crop(bounds)
        require(rgb(cut)==ref['checks'][code]==rgb(file) and cut.tobytes()==file.tobytes())
        if j==4:
            require(full.crop((486,759,551,821)).tobytes()==original.crop((0,4,65,66)).tobytes())
        ticks[code]=dict(native=r['native'],window=rgb(cut),front=r['front'])
    require(set(ticks)==set(CASES))
    return dict(panel=ref['panel'],card=k,crop=bounds,original=rgb(original),
                guide=rgb(file),changes=6 if j==4 else 0,matched=ticks)
def page(path,n):
    data=sp.check_output(['pdftoppm','-f',str(n),'-l',str(n),'-singlefile','-r','288','-png',path])
    return Image.open(io.BytesIO(data)).convert('RGB')
def sides(d):
    original=read(OLD/'panels.json')
    candidate=read(d/'panels.json')
    cuts=read(d/'cuts.json')
    require(len(candidate)==32 and len(cuts)==11)
    item=copy.deepcopy(original)
    center=item['I-11']['images'][2]
    require(center['sha256']==cuts[4]['original']!=cuts[4]['guide'])
    center['sha256']=cuts[4]['guide']
    require(item==candidate,'panel content')
    before=read(OLD/'press.json')
    now=read(d/'press.json')
    notes=[]
    for n in range(1,5):
        a=page(OLD/'Hypertext-The-Folding-Guide.pdf',n)
        b=page(d/TITLE,n)
        require(a.size==b.size==(3168,2448))
        require(rgb(a)==before['rasters_288dpi'][n-1] and rgb(b)==now['rasters_288dpi'][n-1])
        delta=ImageChops.difference(a,b)
        mark=(54*4,20*4,380*4,40*4)
        require(delta.crop(mark).getbbox() is not None)
        delta.paste((0,0,0),mark)
        trace=delta.getbbox()
        if n==2:
            # The first four native rows include the change. Allow for the scaling kernel.
            x,y,w,h=center['box']
            left=(54+2*171+x)*4
            top=(63+y)*4
            delta.paste((0,0,0),(int(left+w*4*24/65)-2,int(top)-2,
                                   int(left+w*4*34/65)+3,int(top)+10))
        require(delta.getbbox() is None,n,trace,delta.getbbox())
        notes.append(dict(side=n,panels=8,delta_besides_margin=trace))
    before.pop('rasters_288dpi')
    now.pop('rasters_288dpi')
    require(before==now and now['layers']==16 and now['loaded_box'] is None)
    with (d/'review.csv').open(encoding='utf-8-sig') as cf:
        reviews=list(csv.DictReader(cf))
    with (OLD/'review.csv').open(encoding='utf-8-sig') as cf:
        old=list(csv.DictReader(cf))
    require(len(reviews)==len(old)==29)
    for i,(a,b) in enumerate(zip(reviews,old),1):
        require(a['Finding']==b['Finding']==f'F{i:02}' and a['Question']==b['Question'])
        require(a['Guide 03']==b['Guide 02'] and a['Proof 03 check'])
        require(a['Physical or follow-up check']==b['Physical or follow-up check'])
    require((d/'abilities.csv').read_bytes()==(OLD/'abilities.csv').read_bytes())
    require(len(list(csv.DictReader((d/'abilities.csv').open())))==19)
    write(d/'sides.json',notes)
    print('32 complete panels, 4 independently rasterized sides, 29 reviews and 19 cited Words agree.',notes)
def controls(d):
    j=4
    im=Image.open(d/'embedded/art-004.png').convert('RGB')
    old=Image.open(OLD/'embedded/art-004.png').convert('RGB')
    def refuse(fn,*args):
        try:fn(*args)
        except ValueError:return
        raise AssertionError('negative accepted')
    bad=im.copy()
    bad.putpixel((25,20),tuple(x^1 for x in im.getpixel((25,20))))
    refuse(compare_old,j,old,old,ICON)
    refuse(compare_old,j,bad,old,ICON)
    tiles={c:im for c in CASES}
    expected={c:rgb(im) for c in CASES}
    refuse(same_cut,'l002',ICON,{**tiles,'E20':bad},expected)
    refuse(same_cut,'l002',ICON,{**tiles,'F15':bad},{**expected,'F15':rgb(bad)})
    refuse(same_cut,'l002',ICON,{c:im for c in CASES[:-1]},expected)
    print('Rejected stale art, symbol damage, a changed native, disagreement and an omitted layout.')
if __name__=='__main__':
    sides(output())
    controls(output())
