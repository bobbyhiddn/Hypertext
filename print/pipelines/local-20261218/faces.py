"""Christmas family backup. Keep every PNG data stream intact, including the original Lots."""
from pathlib import Path
import json,csv,hashlib,struct,subprocess,zlib
D=Path(__file__).resolve().parent
S=D.parent/'parchment-20261215'
P=S/'Parchment'
F=D/'Hypertext-Parchment-Faces.pdf'
ix=json.loads((S/'Paper/index.json').read_text())
cards=[f'w{n:03}' for n in range(1,91)]+[f'l{n:03}' for n in range(1,31)]
rows={row['ID']:row for row in csv.DictReader((P/'Inventory.csv').open())}
def png(k):
    src=(P/ix[k]['file']).read_bytes()
    assert hashlib.sha256(src).hexdigest()==ix[k]['sha256']==rows[k]['SHA-256']
    assert src[16:29]==struct.pack('>II5B',825,1125,8,2,0,0,0)
    i=8
    parts=[]
    while i<len(src):
        n=int.from_bytes(src[i:i+4],'big')
        if src[i+4:i+8]==b'IDAT': parts.append(src[i+8:i+8+n])
        i+=12+n
    assert i==len(src) and parts
    return b''.join(parts)
def draw(n):
    cmd=[]
    def label(x,y,size,font,color,t):
        assert all(c not in t for c in '()\\')
        cmd.append(f'BT {color} rg /{font} {size} Tf {x} {y} Td ({t}) Tj ET')
    teal='.086275 .364706 .32549'
    navy='0.065 0.16 0.25'
    gold='.568627 .380392 .172549'
    label(36,578,11,'B',teal,'H Y P E R T E X T')
    label(153,577,16,'T',navy,'Parchment')
    label(270,578,10,'B',navy,('WORDS' if n<11 else 'LOTS' if n>11 else '2 WORDS  /  6 LOTS')+'     '+ ('%02d / 15'%(n+1)))
    label(563,578,10,'B',teal,'ONE SIDE     /     8 CARDS     /     300 PPI')
    label(36,27,10,'H',navy,'US Letter landscape    /    100%    /    Cut at the ticks    /    2.5 x 3.5 in    /    Keep Words and Lots separate')
    label(548,27,10,'B',teal,'2 inches')
    cmd.append(f'{teal} RG 1 w 612 30 m 756 30 l S')
    for x in (612,684,756): cmd.append(f'{x} 25 m {x} 35 l S')
    cmd.append(f'{gold} RG 0.5 w')
    for x in (36,216,396,576,756):
        for y in (44,560):cmd.append(f'{x} {y} m {x} {y+8} l S')
    for y in (54,306,558):
        for x in (26,758):cmd.append(f'{x} {y} m {x+8} {y} l S')
    for j in range(8):
        x=36+180*(j%4)
        y=306-252*(j//4)
        cmd.append(f'q {x} {y} 180 252 re W n 198 0 0 270 {x-8.88:.2f} {y-9.12:.2f} cm /I{j} Do Q')
    return ('\n'.join(cmd)+'\n').encode()
def build():
    def obj(s):
        pos.append(out.tell())
        out.write(f'{len(pos)} 0 obj\n'.encode()+(s.encode() if isinstance(s,str) else s)+b'\nendobj\n')
    def stream(data,props=''):
        obj(f'<< {props} /Length {len(data)} >>\nstream\n'.encode()+data+b'\nendstream')
    pos=[]
    with F.open('xb') as out:
        out.write(b'%PDF-1.7\n%\xe2\xe3\xcf\xd3\n')
        obj('<< /Type /Catalog /Pages 2 0 R /ViewerPreferences << /PrintScaling /None /Duplex /Simplex >> >>')
        kids=' '.join(f'{6+10*i} 0 R' for i in range(15))
        obj(f'<< /Type /Pages /Count 15 /Kids [{kids}] >>')
        for face in ('Helvetica','Helvetica-Bold','Times-Bold'):obj('<< /Type /Font /Subtype /Type1 /BaseFont /'+face+' >>')
        for n in range(15):
            ids=' '.join(f'/I{j} {8+n*10+j} 0 R' for j in range(8))
            obj(f'<< /Type /Page /Parent 2 0 R /MediaBox [0 0 792 612] /Resources << /Font << /H 3 0 R /B 4 0 R /T 5 0 R >> /XObject << {ids} >> >> /Contents {7+10*n} 0 R >>')
            stream(draw(n))
            for k in cards[n*8:n*8+8]:
                stream(png(k),'/Type /XObject /Subtype /Image /Width 825 /Height 1125 /BitsPerComponent 8 /ColorSpace /DeviceRGB /Filter /FlateDecode /DecodeParms << /Predictor 15 /Colors 3 /BitsPerComponent 8 /Columns 825 >>')
        offset=out.tell()
        out.write(f'xref\n0 {len(pos)+1}\n0000000000 65535 f \n'.encode())
        for p in pos:out.write(f'{p:010} 00000 n \n'.encode())
        out.write(f'trailer\n<< /Size {len(pos)+1} /Root 1 0 R >>\nstartxref\n{offset}\n%%EOF\n'.encode())
    print(F.name,F.stat().st_size)
if __name__=='__main__':build()
