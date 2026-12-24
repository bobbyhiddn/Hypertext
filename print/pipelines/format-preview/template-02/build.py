"""A repeatable, local template for the two printed Word pilots."""
from recipes import *
from frame import print_fit,reflow
from itertools import pairwise
import argparse
breaks={
    'w003':([7,15,28,36],[9,9,8,9]),
    'w004':([14,26,36,46],[8,8,8,8])
}
def layout(k,g,h,words,p):
    factor=(100+g)/100
    top,end=p['area']
    ends,gaps=breaks[k]
    lines=[words[i:j] for i,j in pairwise([0]+ends)]
    require(ends[-1]==len(words) and all(lines))
    heading=h['b']
    height=(heading[3]-heading[1])*factor
    positions=[[(h,518-(heading[2]-heading[0])*factor/2,top+4)]]
    first=top+4+height+6+max(w['base']-w['b'][1] for w in lines[0])*factor
    last=end-4-max(w['b'][3]-w['base'] for w in lines[-1])*factor
    for j,line in enumerate(lines):
        width=(sum(w['b'][2]-w['b'][0] for w in line)+gaps[j]*(len(line)-1))*factor
        require(width<=878,k,g,j,width)
        base=first+(last-first)*j/(len(lines)-1)
        if k=='w004' and j in (1,2):base-=1.25
        x=518-width/2
        row=[]
        for w in line:
            a,b,r,d=w['b']
            row.append((w,x,base+(b-w['base'])*factor))
            x+=factor*(r-a+gaps[j])
        positions.append(row)
    return positions

def draw(out,positions,g):
    scale=(100+g)/100
    seen=[];marks=[];gaps=[];records=[]
    for j,row in enumerate(positions):
        occ={};start=0;line=[]
        for t,x,y in row:
            l,b,rgba=plot(t,x,y,scale)
            alpha=rgba.getchannel('A')
            u,v,U,V=alpha.point(lambda z:255 if z>=95 else 0).getbbox()
            bb=l+u,b+v,l+U,b+V
            require(bb[0]-start>=4,'word gap',start,bb)
            start=bb[2]
            for i,a in enumerate(alpha.tobytes()):
                if a<95:continue
                col=l+i%rgba.width
                occ.setdefault(col,set()).add(b+i//rgba.width)
            out.paste(rgba,(l,b),alpha)
            line.append(dict(word=t.get('token','ABILITY'),index=t.get('id'),mask=t['digest'],
                          original=t['b'],placed=bb,xy=[round(x,4),round(y,4)],scale=scale))
        if seen:
            prev=seen[-1]
            gaps.append(min(min(q)-max(prev[c+i])-1 for c,q in occ.items()
                        for i in range(-4,5) if c+i in prev))
        marks.append([min(occ),min(min(q) for q in occ.values()),
                      max(occ)+1,max(max(q) for q in occ.values())+1])
        seen.append(occ);records.append(line)
    return records,gaps,marks

def build(k,g,folder):
    im,h,tiles,repairs,cc,hc=samples(k)
    plan=read(F/'whole-face-02/words.json')[k][str(g)]
    require(edition[k]['label'] in ['MIGHTY','SCATTER'] and g in (15,20))
    require(all(m['overlap']>=.87 and m['coverage']>=.87 and
                min(r['fraction'] for r in m['matches'])>=.8 for m in repairs),'donor evidence')
    out,ledger=reflow(im,plan,cc+hc)
    layout_rows=layout(k,g,h,tiles,plan)
    rec,gaps,marks=draw(out,layout_rows,g)
    rows=[' '.join(s['word'] for s in line) for line in rec]
    require(' '.join(rows[1:])==controls(k)[1]['ABILITY_TEXT'],'changed text',rows)
    top,end=plan['area']
    edge=[marks[0][1]-top,end-marks[-1][3]]
    changed=ImageChops.difference(out,im).getbbox()
    left,y,r,bot=changed
    print(k,g,'gaps',gaps,'limits',edge,'box',changed,marks)
    require(left>=43 and y>=625 and r<=993 and bot<=1458,'art or frame')
    require(all(abs(a+x-1036)<=3 and x-a<=878 for a,b,x,y in marks),'off axis or overflow')
    require(min(edge)>=3 and gaps[0]>=5 and min(gaps)>=4,'spacing',gaps,edge)
    require(pixels(print_fit(im))==pixels(Image.open(R/edition[k]['print']).convert('RGB')),'frame fit')
    proof=cropprint(print_fit(out))
    original=cropprint(Image.open(R/edition[k]['print']).convert('RGB'))
    require(420<=ImageChops.difference(proof,original).getbbox()[1],'print drift')
    write(folder/'record.json',dict(contract='hypertext/local-spacing/v1',key=k,gain=g,
         approved=False,art_generated=False,physical=None,source=edition[k],text=rows,
         contacts=repairs,rows=ledger,gaps=gaps,rectangles=marks,edge=edge,strokes=rec,
         changes=changed,original=pixels(im),native=pixels(out),trim=pixels(proof)))
    out.save(folder/'native.png')
    proof.save(folder/'trim.png',dpi=(300,300))
    original.save(folder/'original.png',dpi=(300,300))
    out.crop((38,620,995,end+46)).resize((1436,round((end+46-620)*1.5))).save(folder/'panel.png')

def run(path):
    path.mkdir()
    for k in breaks:
        for g in [15,20]:
            sub=path/(k+'-'+str(g))
            sub.mkdir()
            try:build(k,g,sub)
            except ValueError as e: print('HELD',k,g,e)
if __name__=='__main__':
    parser=argparse.ArgumentParser()
    parser.add_argument('output',type=Path)
    run(parser.parse_args().output)

