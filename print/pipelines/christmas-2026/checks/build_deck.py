"""Build US Letter, poker-size home sheets from the verified Babel print masters."""
from pathlib import Path
from hashlib import sha256
import json,io,math
from reportlab.pdfgen.canvas import Canvas
from reportlab.lib.utils import ImageReader
from reportlab.lib.colors import HexColor
from reportlab import rl_config
from PIL import Image
D=Path(__file__).resolve().parent
O=D.parent
rows=json.loads((D/'deck.json').read_text())
assert len(rows)==122
rl_config.useA85=0
ink=HexColor('#172941')
grey=HexColor('#566273')
rasters={}
for row in rows:
    p=Path(row["print"])
    assert sha256(p.read_bytes()).hexdigest()==row["print_sha256"],p
    with Image.open(p) as src:
        assert src.size==(825,1125)
        # Remove only the printer's bleed, centered on the 750 x 1050 punch.
        im=src.crop((37,37,787,1087)).convert("RGB")
        data=io.BytesIO()
        im.save(data,'JPEG',quality=93,optimize=True,subsampling=0)
        data.seek(0)
        rasters[row["deck"],row["id"]]=ImageReader(data)
def marks(c):
    c.setStrokeColor(grey)
    c.setLineWidth(0.45)
    for i in range(5):
        x=36+i*180
        c.line(x,43,x,52)
        c.line(x,560,x,569)
    for j in range(3):
        y=54+j*252
        c.line(25,y,34,y)
        c.line(758,y,767,y)
    c.setStrokeColor(HexColor('#ADB1B3'))
    c.setLineWidth(0.27)
    # Hairline guides remain visible between dark navy frames after outside cuts.
    for i in range(1,4):
        x=36+i*180
        c.line(x,54,x,558)
    c.line(36,306,756,306)
def run(duplex):
    dest=O/('Hypertext-Duplex.pdf' if duplex else 'Hypertext-Faces.pdf')
    c=Canvas(str(dest),pagesize=(792,612),pageCompression=1,invariant=1)
    c.setTitle('Hypertext  /  Babel Alpha  /  '+('Duplex' if duplex else 'Faces only'))
    c.setAuthor('Hypertext')
    count=0
    for deck,title,n in [('cards','Words',90),('lots','Lots',30)]:
        c.bookmarkPage(deck)
        c.addOutlineEntry(title,deck)
        for sheet,start in enumerate(range(1,n+1,8),1):
            count+=1
            end=min(start+7,n)
            for back in range(1+int(duplex)):
                c.setFillColor(ink)
                c.setFont('Helvetica-Bold',10)
                c.drawString(38,579,'H Y P E R T E X T     /     B A B E L     A L P H A')
                c.setFont('Helvetica',10)
                face='Backs' if back else 'Fronts'
                c.drawRightString(754,579,f'{title}     /     {start:03d} - {end:03d}     /     {face}      •      Sheet {count} of 16')
                for i in range(8):
                    col=i%4
                    if back: col=3-col
                    x=36+180*col
                    y=306-(i//4)*252
                    if i+start<=n:
                        c.drawImage(rasters[deck,0 if back else i+start],x,y,180,252)
                    else:
                        c.setFillColor(grey)
                        c.setFont('Helvetica',8)
                        c.drawCentredString(x+90,y+122,'LEAVE BLANK')
                marks(c)
                c.setFillColor(grey)
                c.setFont('Helvetica',8.6)
                how='Two-sided   /   Flip on short edge   /   Cut from the front' if duplex else 'One-sided   /   Use opaque sleeves with a backing card'
                c.drawString(38,29,'US Letter   /   Actual size 100%   /   '+how)
                c.drawRightString(667,29,'1 inch')
                c.setStrokeColor(ink)
                c.setLineWidth(0.65)
                c.line(680,32,752,32)
                for x in (680,752): c.line(x,29,x,35)
                c.showPage()
    assert count==16
    c.save()
    print(dest,dest.stat().st_size)
run(False)
run(True)
