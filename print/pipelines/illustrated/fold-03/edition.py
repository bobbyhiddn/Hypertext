"""Immutable proof inputs and deterministic guide binding. No option is selected."""
import json, os, subprocess as sp, hashlib, functools
from pathlib import Path
from PIL import Image
ROOT = Path(__file__).resolve().parent
BASE = ROOT.parents[1]
OLD = ROOT.parent/'fold-02'
PREVIEW = BASE/'format-preview'
M = PREVIEW/'matched-01'
CASES = ('D15','E15','F15','D20','E20','F20')
TITLE = 'Hypertext-Folding-Guide-03.pdf'
assert __debug__, 'Run without optimization'
def require(ok,*msg):
    if not ok:
        raise ValueError(('Input or print mismatch', *msg))
def output():
    name = os.environ.get('PROOF_RUN','first')
    require(name in ('first','second') or (name.startswith('test') and name[4:].isdigit()),name)
    return ROOT/name
def digest(path):
    h = hashlib.sha256()
    with path.open('rb') as stream:
        for b in iter(lambda:stream.read(1048576),b''):
            h.update(b)
    return h.hexdigest()
def rgb(im):
    require(im.mode=='RGB',im.mode)
    return hashlib.sha256(im.tobytes()).hexdigest()
def read(path):
    return json.loads(path.read_text())
def write(path,obj):
    path.write_text(json.dumps(obj,ensure_ascii=False,sort_keys=True,indent=1)+'\n')
def pin(path,prefix):
    require(digest(path).startswith(prefix),path)
def seals():
    for folder,expected in ((M,'3b08ab947c873d38'),(OLD,'60d4ae1074d6b303')):
        pin(folder/'SHA256SUMS',expected)
        sp.run(['sha256sum','--quiet','-c','SHA256SUMS'],check=True,cwd=folder)
    pin(M/'cards.json','d96c332d621730b9')
    pin(M/'guide-inputs.json','d8be9e9eb97d9d92')
def card(i):
    require(i!=0)
    return ('w' if i>0 else 'l')+f'{abs(i):03d}'
@functools.cache
def inputs():
    pin(M/'cards.json','d96c332d621730b9')
    pin(M/'guide-inputs.json','d8be9e9eb97d9d92')
    data=read(M/'cards.json')['cases']
    refs=read(M/'guide-inputs.json')
    require(set(data)==set(CASES) and len(refs)==11)
    return (data,refs)
def record(k,case):
    row, = [r for r in inputs()[0][case] if r['id']==k]
    require(row['case']==case and row['stem']==k+'-'+case[1:]+case[0],k,case)
    return row
def location(row,ext):
    path=(PREVIEW/row['source']/(row['stem']+ext)).resolve()
    require(path.is_relative_to(PREVIEW) and path.is_file(),path)
    return path
def native(row):
    with Image.open(location(row,'-native.png')) as f:
        im=f.convert('RGB')
    require(im.size==(1024,1536) and rgb(im)==row['native'],row['id'],row['case'])
    return im
def same_cut(k,area,tiles,expected):
    require(set(tiles)==set(expected)==set(CASES),k)
    require(all(rgb(v)==expected[c] for c,v in tiles.items()),k,area)
    require(len(set(expected.values()))==1,k,area,'split required')
    first=tiles[CASES[0]]
    require(all(first.size==v.size and first.tobytes()==v.tobytes() for v in tiles.values()),k,area)
    return first
def common(i,area,original):
    # The template requests only this window. Nothing outside it becomes guide art.
    k=card(i)
    ref, = [q for q in inputs()[1] if q['id']==k and q['crop']==list(area)]
    require(rgb(original.crop(area))==ref['original'],k,area)
    tiles={case:native(record(k,case)).crop(area) for case in CASES}
    return same_cut(k,area,tiles,ref['checks'])
