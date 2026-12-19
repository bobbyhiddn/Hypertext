set -e
export PLAYWRIGHT_BROWSERS_PATH=/home/cap/.hermit/primes/.workspaces/cap/beltbattles-artcat/ms-playwright; 
python3 check_files.py served
cmp checks/local.sha256 checks/served.sha256
python3 - <<'PY'
from urllib.request import urlopen
from urllib.error import HTTPError
from pathlib import Path
for x in [*sorted({f.name for f in Path('../type-study/site').glob('*') if f.is_file()}-{f.name for f in Path('site').glob('*')}),'Hypertext-Type-Proof.pdf']:
 try: r=urlopen('http://127.0.0.1:7778/hypertext/'+x)
 except HTTPError as e: assert e.code in (404,410);print(x,e.code)
 else: raise AssertionError((x,r.status))
PY
nice -n 19 node verify.mjs http://127.0.0.1:7778/hypertext/
nice -n 19 node links.mjs http://127.0.0.1:7778/hypertext/
nice -n 19 node inspect.mjs http://127.0.0.1:7778/hypertext/ | tail -2
