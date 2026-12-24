from source import *
import subprocess
def git(*args):
 return subprocess.check_output(['git',*args],cwd=repo)
checks=[]
assert len(manifest)==122
for row in manifest:
 f=row['print']; master=repo/f
 oid=git('show','49bdd0e0:'+f).decode().split('sha256:')[1].split()[0]
 assert oid==row['print_sha256']==sha256(master.read_bytes()).hexdigest()
 src=row['source']
 assert git('rev-parse','66980122:'+src)==git('rev-parse','HEAD:'+src)
 assert sha256((repo/src).read_bytes()).hexdigest()==row['source_sha256']
 checks.append((f,oid,src,row['source_sha256']))
(out/'september.json').write_text(json.dumps(checks,indent=1))
print(len(checks),'of 122 match, including backs')
