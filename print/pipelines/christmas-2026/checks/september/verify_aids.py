"""Independent PDF extraction and raster checks. Run with system Python."""
from PIL import Image,ImageChops,ImageStat
from pathlib import Path
from subprocess import check_output,run
from xml.etree import ElementTree as ET
import re,math
t=Path(__file__).resolve().parent
d=t.parents[1]
def cmd(*args):return check_output(args,text=True)
def render(pdf,n,name,z=144):
    run(['pdftoppm','-singlefile','-f',str(n),'-l',str(n),'-r',str(z),'-png',pdf,t/name],check=True)
    return Image.open(t/(name+'.png')).convert('RGB')
for tag,pages in [('First-Turn',2),('Print-Check',1)]:
    pdf=t/f'Hypertext-{tag}.pdf'
    meta=cmd('pdfinfo',pdf)
    assert re.search(r'Pages:\s+'+str(pages)+r'\b',meta)
    assert re.search(r'Page size:\s+612 x 792 pts',meta)
    xml=ET.fromstring(cmd('pdftotext','-bbox',pdf,'-'))
    nodes=xml.findall('.//{*}page')
    assert len(nodes)==pages
    full=' '.join(cmd('pdftotext','-layout',pdf,'-').split())
    terms=(['Keep BUILD','seven' if 'seven' in full else '7 WORDS','ELDER','HEBREW' if 'HEBREW' in full else 'Hebrew','banah','oikodomeo','LORE','SODOM','GLORIOUS' if 'GLORIOUS' in full else 'Glorious','Sheol','Wreath','NOUN','NAME','clockwise','discard','First shared match'] if pages==2 else ['100%','1 inch','MIGHTY','SODOM','those','KEEP OUT'])
    assert all(x in full for x in terms),[x for x in terms if x not in full]
    assert '\ufffd' not in full and '\x00' not in full
    for n,page in enumerate(nodes,1):
        rect=[]
        for obj in page.findall('.//{*}word'):
            a,b,c,e=[float(obj.attrib[k]) for k in ('xMin','yMin','xMax','yMax')]
            assert a>=30 and c<=582 and b>=24 and e<=770,(obj.text,a,b,c,e)
            for x,y,u,v,word in rect:
                if min(u,c)-max(x,a)>1.8 and min(v,e)-max(y,b)>2.1:
                    raise AssertionError(('words overlap',word,obj.text,n))
            rect.append((a,b,c,e,obj.text))
        im=render(pdf,n,tag+str(n))
        assert im.size==(1224,1584)
        im.resize((612,792),Image.Resampling.LANCZOS).save(t/(tag+str(n)+'.jpg'),quality=92)
        print(tag,n,len(rect),'words, within margins, no overlapping words')
    if pages==1:
        ls=cmd('pdfimages','-list',pdf).splitlines()[2:]
        assert len(ls)==3 and all(re.search(r'\b750\s+1050\b',x) and re.search(r'\b300\s+300\b',x) for x in ls)
        for j,num in enumerate((2,3,38)):
            sheet=1+(num-1)//8
            deck=render(d/'Hypertext-Faces.pdf',sheet,'face'+str(sheet))
            x,y=36+180*((num-1)%4),54+252*(((num-1)%8)//4)
            u=36+180*j
            orig=deck.crop((2*x+4,2*y+4,2*x+356,2*y+500))
            prev=im.crop((2*u+4,292,2*u+356,788))
            err=max(ImageStat.Stat(ImageChops.difference(orig,prev)).mean)
            print('Sample',num,'vs sheet',sheet,'max mean channel error',round(err,3))
            assert err<1
        assert all(max(im.getpixel((x,924)))<180 for x in range(108,249))
        print('Three 300 dpi samples at 2.5 x 3.5 inches, 72 pt scale bar. Paper remains untested.')
print('PASS')

