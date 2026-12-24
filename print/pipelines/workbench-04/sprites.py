"""Pack one original-ink sheet per Word. Leave space between sprites for the AVIF filter."""
from ink04 import *
from archive import encode
def pack(tiles):
    trimtiles=[]
    for n,(rgba,u,v) in enumerate(tiles):
        box=rgba.getchannel('A').getbbox()
        cut=rgba.crop(box)
        trimtiles.append((cut.height,cut.width,n,cut,u+box[0],v+box[1]))
    atlas=Image.new('RGB',(960,1350),PAPER)
    x=y=4;high=0;rects=[None]*len(tiles)
    for h,w,n,cut,u,v in sorted(trimtiles,reverse=True):
        if x+w+4>atlas.width:x=4;y+=high+8;high=0
        atlas.paste(cut,(x,y),cut.getchannel('A'))
        rects[n]=[x,y,w,h,u,v]
        x+=w+8;high=max(high,h)
    assert y+high+4<=atlas.height
    return atlas.crop((0,0,atlas.width,y+high+4)),rects
def media(dest,k,s,q0=63,q1=90):
    im,old,base,tiles,offsets,fields=s
    atlas,rects=pack(tiles)
    background=trim(base)
    link={}
    for tag,image,quality,sub in [('stock',background,q0,'4:2:0'),('ink',atlas,q1,'4:4:4')]:
        data=encode(image,quality,sub,5);path=f'{k}-{tag}.avif'
        link[tag]=[path,sha(data),len(data)]
        (dest/path).write_bytes(data)
        pic=Image.open(io.BytesIO(data)).convert('RGB')
        assert pic.size==image.size
        if tag=='ink':decoded=pic
    # Verify dark strokes and small accents survive compression. Check full support, including fringes.
    stats=[]
    for x,y,w,h,*_ in rects:
        src=atlas.crop((x,y,x+w,y+h))
        dst=decoded.crop((x,y,x+w,y+h))
        a=src.convert('L');b=dst.convert('L')
        core=a.point(lambda x:255 if x<102 else 0)
        assert core.getbbox()
        miss=ImageChops.multiply(core,b.point(lambda x:255 if x>=142 else 0)).histogram()[255]
        gain=q.c.strength(dst)-q.c.strength(src)
        stats.append((miss,gain,q.c.strength(dst)))
    assert min(t[2] for t in stats)>200 and not sum(t[0] for t in stats),(k,'article lost in compression')
    print(k,atlas.size,'bytes',sum(v[2] for v in link.values()),'weakest gain',min(t[1]for t in stats),'span',min(t[2]for t in stats))
    return rects,link,stats
def emit(k,dest,run):
    z,g,p,w=DATA[k];s=source(k)
    rects,media_info,audit=media(dest,k,s)
    card={name:value for name,value in z['card'].items() if name in ('WORD','GLOSS','ABILITY_TEXT','OT_VERSE_LINE','NT_VERSE_LINE','HEBREW','GREEK','HEBREW_TRANSLIT','GREEK_TRANSLIT','OT_REFS','NT_REFS','TRIVIA_BULLETS','CARD_TYPE','RARITY_TEXT','STAT_CONTEXT','STAT_COMPLEXITY','STAT_LORE','NUMBER','SERIES')}
    data=dict(card=card,rects=rects,plans=[])
    summary=dict(assets=media_info,ink=audit,views=[])
    for i in range(1,11):
        m=make(i,k)
        out,tr,r=verify(s,m)
        bad=q.c.issues(r['contrast']);assert not bad,(k,i,bad[:3])
        tag=f'{i:02d}-{k}'
        (run/(tag+'.json')).write_text(json.dumps(r,sort_keys=True,ensure_ascii=False))
        out.save(run/(tag+'-native.png'),compress_level=3)
        tr.save(run/(tag+'-trim.png'),compress_level=3)
        data['plans'].append([m['coords'],m['rules']])
        summary['views'].append([tag,r['native'],r['trim'],len(r['contrast']),len(r['clearance']),r['strokes'][0]])
    return data,summary
def create(dest,run):
    run.mkdir(exist_ok=True);dest.mkdir(exist_ok=True)
    assets={};checks={}
    for k in K:assets[k],checks[k]=emit(k,dest,run)
    (run/'checks.json').write_text(json.dumps(checks,indent=1))
    raw=json.dumps(assets,separators=(',',':'),ensure_ascii=False)
    (dest/'layouts.js').write_text('const Studies='+raw+';\n')
    print('coords',len(raw),'total',sum((dest/f).stat().st_size for f in [*[v[0] for k in K for v in checks[k]['assets'].values()],'layouts.js']))
if __name__=='__main__':create(D/'samples',D/'native-check')
