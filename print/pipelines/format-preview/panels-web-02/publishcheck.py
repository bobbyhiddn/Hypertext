"""Compare every served file with the guarded build and preserve the earlier edition."""
from pixels import *
from urllib.request import build_opener,ProxyHandler,HTTPRedirectHandler
from urllib.parse import quote
class OnlyLocal(HTTPRedirectHandler):
 def redirect_request(self,*args):raise ValueError('unexpected redirect')
def check(mode):
 require(mode in ('local','served'))
 n,total=verify0(dest)
 require(n==261 and total<=8*1024**2,n,total)
 a={p.relative_to(dest).as_posix():p for p in dest.rglob('*') if p.is_file()}
 old={line.split('  ',1)[-1] for line in pins0.read_text().splitlines()}
 require(set(a)==old|{'panels.html','panels.js','types.avif'})
 lines=[]
 url='http://127.0.0.1:7778/hypertext/'
 local=build_opener(ProxyHandler({}),OnlyLocal())
 def compare(name):
  with local.open(url+quote(name),timeout=15) as f:
   data=f.read()
   require(f.status==200 and data==a[name or 'index.html'].read_bytes(),name,len(data))
   if name in ('','panels.html'):
    csp=f.headers.get('Content-Security-Policy','')
    print(name or 'root',csp)
    require('sandbox' in csp and 'allow-scripts' in csp and 'allow-same-origin' not in csp,csp)
   return hashlib.sha256(data).hexdigest()
 if mode=='served':compare('')
 for name,p in sorted(a.items()):
  d=compare(name) if mode=='served' else digest(p)
  lines.append(d+'  '+name)
 data='\n'.join(lines)+'\n'
 path=base/f'checks/{mode}.sha256'
 if mode=='served':require((base/'checks/local.sha256').read_text()==data)
 path.write_text(data)
 print(mode,n,total,8*1024**2-total,'free',digest(path))
if __name__=='__main__':check(sys.argv[1])
