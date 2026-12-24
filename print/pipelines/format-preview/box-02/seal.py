from base import *
home=Path('/home/cap')
def group(files):
 return {str(f.relative_to(home)):digest(f) for f in sorted(files) if f.is_file()}
def seal():
 for f in read(base/'receipt.json')['files']:
  p=base/'print03'/f['path']
  require(digest(p)==f['artifact_id'][7:] and f['state']=='delivered' and p.stat().st_size==f['size'])
 for name,sha in pins['inputs'].items():require(digest(home/name)==sha['sha256'],name)
 for folder in [T,base]:
  for p in folder.glob('*.py'):
   if folder==T:pinned(p,'code_and_checks')
 for name,commit in pins['source_revisions'].items():
  require(not subprocess.check_output(['git','-C',home/name,'status','--porcelain']))
  require(subprocess.check_output(['git','-C',home/name,'rev-parse','HEAD']).decode().strip()==commit)
 data=dict(upstream=group([T/'manifest.json',F/'box-studies-01/cards.py',F/'box-studies-01/proofboxes.py']),
   sources=group([*base.glob('*.py'),base/'README.md',base/'receipt.json',base/'verification.json',*base.glob('checks/*')]),
   outputs=group([f for d in ('trial01','trial02','print03','print04') for f in (base/d).glob('*')]))
 require(len(data['outputs'])==160)
 path=base/'manifest.json'
 if sys.argv[1:]==['--check']:require(read(path)==data)
 else:require(not path.exists());write(path,data)
 print('box-02 sealed',digest(path)[:16],len(data['outputs']),'files, both git trees clean')
if __name__=='__main__':seal()
