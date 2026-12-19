"""A single 300 ppi RGB comparison. Labels are outside the three card trims."""
from verify import *
from PIL import ImageFont
from io import BytesIO
FONT=Path('/home/cap/Code/Hypertext-Game/assets/fonts')
bold=FONT/'LiberationSerif-Bold.ttf'
sans=FONT/'LiberationSans-Regular.ttf'
labels=['Christmas original','Full width','Left column']
anchors=[(30,109),(810,109),(1590,109)]
def title_line(d,cx,label,suffix):
    f=ImageFont.truetype(str(bold),51)
    sf=ImageFont.truetype(str(sans),35)
    w=d.textlength(label,font=f)
    v=d.textlength(suffix,font=sf)+40 if suffix else 0
    start=round(cx-(w+v)/2)
    boxes=[]
    for x,y,content,ff,ink in [(start,71,label,f,'#FFF5DF'),(round(start+w+40),68,suffix,sf,'#F4C879')]:
        if not content:continue
        box=d.textbbox((x,y),content,font=ff,anchor='ls')
        l,t,r,b=box
        require(cx-360<=l<r<=cx+360 and 12<=t<b<=94)
        boxes.append(box)
        d.text((x,y),content,font=ff,anchor='ls',fill=ink)
    if suffix:
        c=round(start+w+20)
        d.polygon([(c-4,56),(c,51),(c+4,56),(c,61)],'#C0904D')
    return boxes
def compare(panels):
    a=Image.new('RGB',(2370,1189),'#122337')
    d=ImageDraw.Draw(a)
    labelboxes=[]
    for i,(x,y) in enumerate(anchors):
        d.rectangle((x-2,y-2,x+751,y+1051),fill='#B58D56')
        labelboxes.append(title_line(d,x+375,labels[i],'+20% ability' if i else ''))
        a.paste(panels[i],(x,y))
    return a,labelboxes
def confirm(path,panels):
    with Image.open(path) as a:
        require(a.format=='PNG' and a.mode=='RGB' and a.size==(2370,1189))
        require(all(abs(n-300)<.01 for n in a.info['dpi']))
        for tab,(x,y) in zip(panels,anchors,strict=True):
            require(tab.size==(750,1050) and a.crop((x,y,x+750,y+1050)).tobytes()==tab.tobytes())
        require(a.tobytes()==compare(panels)[0].tobytes())
    return digest(path)
def make(folder):
    folder.mkdir()
    panels=[old]
    record={'scope':'MIGHTY only','selection':None,'physical':None,'prior':pixels(old),
          'links':['REQ-PPAUG-046','REQ-PPAUG-052','REQ-PPAUG-053'],'proofs':{},
          'cardTrim':[750,1050],'dpi':300,'anchors':anchors,'fontsOutside':[digest(bold),digest(sans)]}
    for name,dy in [('wide',-318),('column',0)]:
        out,trim,z=build(name,dy)
        z['audit']=audit_face(out,trim,z)
        z['negative']=negatives(out,trim,z)
        record['proofs'][name]=z
        panels.append(trim)
    comparison,record['labels']=compare(panels)
    path=folder/'MIGHTY.png'
    comparison.save(path,dpi=(300,300),compress_level=7)
    record['digest']=confirm(path,panels)
    deps=[*HERE.glob('*.py'),*B.glob('*.py'),T/'manifest.json',F/'trivia-01/selection.json',
          F/'trivia-01/trivia.py',R/'package/hypertext/tgc/processor.py',R/row['print'],R/row['source'],
          T/'draft01/w003-20A.json',F/'whole-face-01/unresolved.json',sources/'edition.json',
          (R/row['source']).parents[1]/'card.json']
    record['dependencies']={str(f):digest(f) for f in sorted(deps)}
    record['versions']=[platform.python_version(),Image.__version__]
    write(folder/'measurement.json',record)
    print(path.name,path.stat().st_size,record['digest'][:16],record['labels'])
    for n,z in record['proofs'].items():
        print(n,len(z['tiles'])-1,'body lines',sum(len(x) for x in z['tiles'][1:]),'words',
              len(z['fields']),'learning fields',sum(t['missed'] for t in z['checks']),'missed',
              len(z['negative']),'negative checks')
if __name__=='__main__':make(HERE/sys.argv[1])
