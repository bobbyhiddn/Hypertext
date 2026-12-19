from pathlib import Path
from PIL import Image,ImageChops,ImageStat
import json,subprocess,tempfile
D=Path(__file__).resolve().parent
rows=json.loads((D/'deck.json').read_text())
def scaled(im):return im.convert('RGB').resize((45,63),Image.Resampling.LANCZOS)
def difference(a,b):return sum(ImageStat.Stat(ImageChops.difference(a,b)).mean)/3
cards={(r['deck'],r['id']):scaled(Image.open(r['print']).crop((37,37,787,1087))) for r in rows}
for both in (False,True):
    pdf=D.parent/('Hypertext-Duplex.pdf' if both else 'Hypertext-Faces.pdf')
    worst=0
    checked=0
    with tempfile.TemporaryDirectory(dir=D) as td:
        subprocess.run(['pdftoppm','-r','144','-png',str(pdf),td+'/check'],check=True)
        pages=sorted(Path(td).glob('check-*.png'))
        assert len(pages)==16*(1+int(both))
        for n,page in enumerate(pages):
            sheet,back=divmod(n,1+int(both))
            deck,start,limit=('cards',sheet*8+1,90) if sheet<12 else ('lots',(sheet-12)*8+1,30)
            with Image.open(page) as im:
                assert im.size==(1584,1224)
                for i in range(8):
                    x=36+(3-i%4 if back else i%4)*180
                    y=54+(i//4)*252
                    cell=scaled(im.crop((2*x,2*y,2*x+360,2*y+504)))
                    if start+i>limit:
                        assert min(ImageStat.Stat(cell).mean)>248
                        continue
                    key=(deck,0 if back else start+i)
                    scores=sorted((difference(cell,ref),k) for k,ref in cards.items())
                    assert scores[0][1]==key and scores[0][0]<7,(page,i,key,scores[:3])
                    worst=max(worst,scores[0][0])
                    checked+=1
        print(pdf.name,'PASS',len(pages),'pages,',checked,'positions, worst mean channel error',round(worst,2))
        assert checked==len(pages)*120//16
