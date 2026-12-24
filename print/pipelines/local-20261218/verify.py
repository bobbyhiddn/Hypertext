from faces import *
from PIL import Image,ImageChops
import tempfile,re,shutil
def tool(*a):
    return subprocess.check_output([str(v) for v in a])
home=S/'Paper/Hypertext-Parchment-Home.pdf'
guide=P/'Print-at-home/Hypertext-Folding-Guide.pdf'
old=json.loads((S/'Paper/verified.json').read_text())
sha=lambda f:hashlib.sha256(f.read_bytes()).hexdigest()
assert sha(guide)==old['guide']['guide'] and sha(home)==old['deck']['pdf']
assert re.search(br'Pages:\s+4\b',tool('pdfinfo',guide))
info=tool('pdfinfo',F)
assert b'792 x 612 pts' in info and re.search(br'Pages:\s+15\b',info)
text=tool('pdftotext','-layout',F,'-').decode().split('\f')
assert all(text[n].count('ONE SIDE')==text[n].count('2 inches')==text[n].count('100%')==1 for n in range(15))
assert '2 WORDS / 6 LOTS' in text[11]
dims=[r.split() for r in tool('pdfimages','-list',F).decode().splitlines()[2:]]
assert len(dims)==120
with tempfile.TemporaryDirectory(dir=D) as d:
    d=Path(d)
    tool('pdfimages',F,d/'i')
    for i,(k,p,r) in enumerate(zip(cards,sorted(d.glob('i-*.ppm')),dims,strict=True)):
        assert int(r[0])==1+i//8 and r[3:6]==['825','1125','rgb'] and r[12:14]==['300','300']
        with Image.open(p) as im:assert hashlib.sha256(im.tobytes()).hexdigest()==ix[k]['pixels'],k
    print('All 90 Words and 30 Lots matched the sealed RGB records at 300 ppi in order.')
    for n in range(15):
        for pdf,page,out in [(F,n+1,'face'),(home,2*n+1,'old')]:
            tool('pdftoppm','-singlefile','-r',144,'-f',page,'-l',page,pdf,d/out)
        with Image.open(d/'face.ppm') as a,Image.open(d/'old.ppm') as b:
            assert a.size==b.size==(1584,1224)
            for box in [(48,84,1536,1140),(1214,1150,1520,1180)]:
                diff=ImageChops.difference(a.crop(box),b.crop(box))
                if diff.getbbox() is not None: print(n+1,box,diff.getbbox(),diff.getextrema(),flush=True); diff.save(D/'observed.png'); raise ValueError('Render mismatch')
            if n==11:a.resize((792,612),Image.Resampling.LANCZOS).save(D/'sheet12.png')
    print('All 15 rendered grids, trim marks and rulers match the 15 original front sheets at 144 dpi.')
record={'project':'851b5281b2414382','requirements':['REQ-PPAUG-041','REQ-PPAUG-058','REQ-PPAUG-059'],'fronts_pdf':sha(F),'source_home_pdf':sha(home),'guide':sha(guide),'faces':cards,'ppi':300,'rendered_comparison_dpi':144,'original_grids':15,'two_inch_rules':15,'paper_test':None}
(D/'verified.json').write_text(json.dumps(record,indent=2)+'\n')
shutil.copyfile(guide,D/guide.name)
assert sha(D/guide.name)==sha(guide)
