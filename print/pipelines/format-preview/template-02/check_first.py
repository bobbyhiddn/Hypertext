"""Audit the six existing full-card options and both delivery sheets, read only."""
import json,os,sys,subprocess
from pathlib import Path
D=Path(__file__).resolve().parent
prev=D.parent/'panel-options-01'
sys.path[:0]=[str(prev/'base'),str(prev)]
os.chdir(prev)
import options as old
from settings import *
from frame import row_map
from PIL import ImageDraw
orig_fit=old.print_fit
def monitor(im):
    global candidate
    candidate=im.copy()
    return orig_fit(im)
old.print_fit=monitor
pdf=prev/'first/Hypertext-panel-options.pdf'
def run(*argv):
    return subprocess.check_output(argv)
assert '792 x 612 pts' in run('pdfinfo',pdf).decode()
images=run('pdfimages','-list',pdf).decode().splitlines()[2:]
assert len(images)==2 and all(r.split()[3:5]==['3300','2550'] and r.split()[12:14]==['300','300'] for r in images)
run('pdfimages','-png',pdf,str(D/'inspect/sheet'))
report={}
thumb=Image.new('RGB',(1650,1275),'#ccc')
for i,k in enumerate(('w003','w004')):
    src=master(k)
    page=Image.open(D/('inspect/sheet-%03d.png'%i)).convert('RGB')
    for offset in [0,3,8]:
        p=page.crop((0,169+offset,3300,170+offset))
        assert p.crop((2600,0,3200,1)).getcolors()==[(600,(24,44,65))]
        assert p.getpixel((2599,0))==p.getpixel((3200,0))==(255,255,255)
    thumb.paste(page.resize((825,638)),(0,i*638))
    mosaic=Image.new('RGB',(1840,1536))
    for j in range(4):
        tag=k+str(j)
        tr=Image.open(prev/'first'/(tag+'.png')).convert('RGB')
        x=90+790*j
        assert pixels(page.crop((x,395,x+750,1445)))==pixels(tr)
        x,y=90+1580*(j%2),1518+441*(j//2)+51
        detail=tr.crop((0,404,750,586)).resize((1500,364),Image.Resampling.LANCZOS)
        assert pixels(page.crop((x,y,x+1500,y+364)))==pixels(detail)
        if j==0:
            assert pixels(tr)==pixels(cropprint(Image.open(R/edition[k]['print']).convert('RGB')))
            candidate=src
        else:
            orig,out,log=old.card(k,j)
            z=read(prev/'first'/(tag+'.json'))
            assert pixels(out)==z['trim']==pixels(tr) and pixels(candidate)==z['native']
            assert pixels(orig)==pixels(cropprint(orig_fit(src)))
            assert ImageChops.difference(src,candidate).getbbox()[1]>=625
            assert ImageChops.difference(orig,tr).getbbox()[1]>=420
            logs=[]
            for left in (True,False):
                cost=sum(b-a for n,a,b,cols in z['plan'] if n!='languages' or (cols[0][0]<497)==left)
                m=row_map(z['plan'],cost,left)
                ranges=[('OT heading',419,789,611,818),('OT verse',81,827,956,897),
                 ('NT heading',420,921,610,949),('NT verse',81,962,955,1001),
                 ('Hebrew heading',124,1050,456,1085),('Hebrew',114,1089,472,1151),
                 ('left italic',152,1152,429,1186),('OT Refs',93,1189,487,1219),
                 ('trivia-heading',412,1253,608,1283),('three facts',90,1286,963,1432)]
                if not left:ranges=[('Greek heading',672,1051,828,1081),
                      ('Greek',560,1088,920,1152 if k=='w003' else 1145),
                      ('right italic',600,1152 if k=='w003' else 1146,906,1182),
                      ('NT Refs',538,1189,961,1219)]
                for name,l,y,r,d in ranges:
                    matched=0;miss=[];deltas=set()
                    for t in range(y,d):
                        q=src.crop((l,t,r,t+1))
                        if q.getchannel('R').getextrema()[0]>=115:continue
                        if t not in m:miss.append(t);continue
                        a=m.index(t)
                        deltas.add(a-t)
                        if candidate.crop((l,a,r,a+1)).tobytes()!=q.tobytes():miss.append(t)
                        else:matched+=1
                    assert matched>0
                    logs.append([name,matched,miss,sorted(deltas)])
            print(tag,[(n,f) for n,h,f,ds in logs if f],[(n,h,ds) for n,h,f,ds in logs if n in ('NT verse','OT Refs','NT Refs')])
            report[tag]=dict(fields=logs,trim=pixels(tr),native=pixels(candidate),gaps=z['gaps'])
        mosaic.paste(candidate.crop((54,684,974,1452)),((j%2)*920,(j//2)*768))
    mosaic.save(D/('inspect/'+k+'-prior.png'))
    thumb.paste(mosaic.resize((766,639)),(853,i*638))
thumb.save(D/'inspect/first.jpg',quality=94)
write(D/'inspect/comparison-01.json',report)
print('verified prints',len(report),'variants, 2 originals, 8 details, 2 bars')

