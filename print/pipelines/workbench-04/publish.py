"""Assemble only public-facing assets. Verify names, historical links and byte equality on Shore."""
import sys,shutil
from archive import *
from urllib.request import build_opener,ProxyHandler,HTTPRedirectHandler
from urllib.parse import quote
from concurrent.futures import ThreadPoolExecutor
URL='http://127.0.0.1:7778/hypertext/'
site=D/'site'
def candidates(target,build):
    src=D/build/'assets'
    for group in (src,D/'ui'):
        for p in entries(group):
            f=target/p.relative_to(group)
            f.parent.mkdir(exist_ok=True,parents=True);shutil.copyfile(p,f)
    css='''<style>
    .worklink{display:block;color:#172125;background:#f1d298;border-radius:6px;font:600 14px system-ui;text-decoration:none;margin-left:22px;padding:9px 15px;white-space:nowrap}
    .worklink:hover{background:#ffebc5}
    @media(max-width:780px){.worklink{font-size:13px;padding:8px;margin-left:10px}.worklink span{display:none}.mast .notesButton span,.trialLink span{display:none}}
    @media(max-width:540px){.mast .brand{font-size:0;gap:0}.mast .brand svg{width:30px}.worklink{margin-left:6px}.mast{padding:0 10px}}
    </style>'''
    for name in ['index.html','prints.html']:
        p=target/name;t=p.read_text()
        original='<span class="mastTitle">Card comparison</span>'
        assert t.count(original)==1
        p.write_text(t.replace(original,'<a class="worklink" href="workbench.html#01-w003"><span>Layout </span>Workbench</a>').replace('</head>',css+'</head>'))
    for path in entries(REF):
        if path.suffix=='.webp' and not path.name.startswith('w003'):
            a=target/path.relative_to(REF).with_suffix('.avif')
            assert Image.open(path).size==Image.open(a).size==(750,1050)
        elif path.name not in ('deck.js','index.html','prints.html'):
            assert path.read_bytes()==(target/path.relative_to(REF)).read_bytes(),path
def manifest(folder):
    paths=entries(folder)
    assert len(paths)<=512 and size(folder)<=8388608
    assert all(f.suffix in ('.html','.js','.css','.avif','.webp') and not f.is_symlink() for f in paths)
    return {f.relative_to(folder).as_posix():sha(f.read_bytes()) for f in paths}
def pin():
    candidates(site,'build01')
    candidates(D/'recheck','build02')
    stamps=manifest(site)
    assert stamps==manifest(D/'recheck')
    (D/'checks/local.sha256').write_text(''.join(a+'  '+f+'\n' for f,a in stamps.items()))
    print(len(stamps),'files',size(site),'bytes',8388608-size(site),'free','identical builds')
class NoRedirect(HTTPRedirectHandler):
    def redirect_request(self,*args):raise ValueError('unexpected redirect')
def check(path,tag):
    stamps=manifest(path)
    def get(name):
        client=build_opener(ProxyHandler({}),NoRedirect())
        with client.open(URL+quote(name),timeout=20) as response:
            data=response.read()
            assert response.status==200 and data==(path/(name or 'index.html')).read_bytes(),name
            if name in ('','workbench.html'):
                policy=response.headers['Content-Security-Policy']
                assert 'sandbox' in policy and 'allow-scripts' in policy and 'allow-same-origin' not in policy
                print(name or 'root',policy)
            return sha(data)
    get('')
    with ThreadPoolExecutor(4) as pool:observed=dict(zip(stamps,pool.map(get,stamps)))
    assert observed==stamps
    file=D/'checks'/(tag+'.sha256')
    file.write_text(''.join(a+'  '+f+'\n'for f,a in observed.items()))
    if tag=='served':assert (D/'checks/local.sha256').read_bytes()==file.read_bytes()
    print(tag,len(observed),'files verified',size(path),'bytes')
if __name__=='__main__':
    action=sys.argv[1]
    if action=='assemble':pin()
    elif action=='before':check(REF,'before')
    elif action=='served':check(site,'served')
    else:raise ValueError('mode')
