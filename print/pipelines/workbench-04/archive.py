"""Copy the old studies and re-encode only from verified 750 x 1050 originals."""
from pathlib import Path
import json,hashlib,io,shutil,subprocess
from concurrent.futures import ThreadPoolExecutor
from PIL import Image
D=Path(__file__).resolve().parent
F=D.parent/'format-preview'
REF=F/'panels-web-02/site'
repo=Path('/home/cap/Code/Hypertext/.worktrees/christmas-2026')
def git(*a):return subprocess.check_output(['git',*a],cwd=repo)
def sha(data):return hashlib.sha256(data).hexdigest()
data=json.loads((D.parent/'christmas-2026/checks/deck.json').read_text())
rows={('w' if row['deck']=='cards' else 'l')+str(row['id']).zfill(3):row for row in data}
assert len(rows)==122
media=Path(git('rev-parse','--path-format=absolute','--git-common-dir').decode().strip())/'lfs/objects'
def pair(k):
    row=rows[k];path=row['print']
    oid=git('show','66980122:'+path).decode().split('sha256:')[1].split()[0]
    for i,(target,p) in enumerate(((oid,media/oid[:2]/oid[2:4]/oid),(row['print_sha256'],repo/path))):
        raw=p.read_bytes();assert sha(raw)==target
        im=Image.open(io.BytesIO(raw));assert im.size==(825,1125)
        yield i,im.crop((37,37,787,1087)).convert('RGB'),target
def encode(im,q,sub='4:2:0',speed=6):
    buf=io.BytesIO();im.save(buf,'AVIF',quality=q,speed=speed,subsampling=sub,max_threads=1)
    return buf.getvalue()
def entries(root):return sorted(p for p in root.rglob('*') if p.is_file())
def size(folder):return sum(t.stat().st_size for t in entries(folder))
def archive(dest,q,more=()):
    assert len(entries(REF))==261 and size(REF)==8388281
    info=(REF/'deck.js').read_text()
    deck=json.loads(info.split('=',1)[1].strip().rstrip(';'))
    assert len(deck)==122
    change={t['id']:q for t in deck if t['ext']=='webp' and t['id']!='w003'}
    change.update(dict(more))
    for t in deck:
        if t['id'] in change:t['ext']='avif'
    for p in entries(REF):
        if p.stem.split('-')[0] in change and p.parent.name=='cards':continue
        v=dest/p.relative_to(REF);v.parent.mkdir(parents=True,exist_ok=True)
        shutil.copyfile(p,v)
    (dest/'deck.js').write_text('const cards='+json.dumps(deck,separators=(',',':'))+';\n')
    def update(k):
        paths=[]
        for i,im,oid in pair(k):
            if k not in ('w000','l000','w002','l002','l027','w038'):
                im=im.resize((560,784),Image.Resampling.LANCZOS)
            data=encode(im,change[k],speed=5);name=f'cards/{k}-{i}.avif'
            (dest/name).write_bytes(data)
            paths.append([name,oid,change[k],len(data),sha(data)])
        return paths
    with ThreadPoolExecutor(4)as pool:converted=list(pool.map(update,sorted(change)))
    for t in deck:
        for i in (0,1):
            p=dest/'cards'/('%s-%d.%s'%(t['id'],i,t['ext']))
            with Image.open(p) as im:
                im.load();assert im.size in ((750,1050),(560,784))
    print('previous studies',len(entries(dest)),size(dest),'room',8388608-size(dest))
    return converted
if __name__=='__main__':
    out=D/'sizing'
    q=52
    converted=archive(out,q)
    print([[r[0],r[3]] for row in converted for r in row])
