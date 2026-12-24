from settings import *
import platform,PIL,reportlab,subprocess
home=Path('/home/cap')
C=home/'Code/Hypertext/.worktrees/christmas-2026'
fonts=home/'Code/Hypertext-Game/assets/fonts'
def cmd(*args):return subprocess.check_output(args,stderr=subprocess.STDOUT).decode().strip()
pins=[sources/'edition.json',R/'package/hypertext/tgc/processor.py',R/'SKILL.md',C/'SKILL.md',
      *[F/q for q in ('trivia-01/selection.json','trivia-01/trivia.py','whole-face-01/unresolved.json',
        'whole-face-01/lots.json','whole-face-02/words.json','whole-face-03/run-03/l002-15/limits.json',
        'whole-face-03/run-03/l002-20/limits.json')],
      *[fonts/('Liberation'+n+'.ttf') for n in ('Sans-Regular','Serif-Bold','Serif-Regular','Serif-Italic')]]
for k,row in edition.items():
    for t in ('source','print'):
        f=R/row[t];require(digest(f)==row[t+'_sha256'],k,t);pins.append(f)
    if row['role']=='Word':
        f=(R/row['source']).parents[1]/'card.json';require(digest(f)==row['recipe'],k);pins.append(f)
def index(paths):
    return {str(p.relative_to(home)):dict(bytes=p.stat().st_size,sha256=digest(p)) for p in sorted(paths) if p.is_file()}
out=[f for p in ('draft01','draft02','paper01','paper02') for f in (root/p).glob('*')]
for x in read(root/'receipt.json')['files']:
    f=root/'paper01'/x['path']
    require(x['state']=='delivered' and x['artifact_id']=='sha256:'+digest(f) and x['size']==f.stat().st_size)
other=[*root.glob('*.py'),root/'README.md',root/'verification.json',root/'receipt.json',root/'inspect/pages.jpg']
revs={}
for p,expected in [(R,'c0cce295cf7f'),(C,'bdcf901fcf95')]:
    revs[str(p.relative_to(home))]=cmd('git','-C',p,'rev-parse','HEAD')
    require(revs[str(p.relative_to(home))].startswith(expected))
    require(not cmd('git','-C',p,'status','--porcelain'),'check source state',str(p))
data=dict(version='panel-02',base=str(home),source_revisions=revs,inputs=index(pins),outputs=index(out),
          code_and_checks=index(other),python=platform.python_version(),pillow=PIL.__version__,
          reportlab=reportlab.Version,poppler=cmd('pdfimages','-v').splitlines()[0])
file=root/'manifest.json'
if sys.argv[1:]==['--check']:require(read(file)==data,'manifest mismatch')
else:require(not file.exists());write(file,data)
print('clean pins',[(k,len(data[k])) for k in ('inputs','outputs','code_and_checks')],digest(file)[:16])
