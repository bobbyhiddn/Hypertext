"""Replay the exact four retained studies in isolation. Capture native pixels before export."""
from pathlib import Path
import subprocess,sys,hashlib, tempfile,json
D=Path(__file__).resolve().parent
F=D.parent/'format-preview'
def sha(p):return hashlib.sha256(p.read_bytes()).hexdigest()
def load(p):return json.loads(p.read_text())
def one(s,a,b):
 if s.count(a)!=1:raise ValueError(a)
 return s.replace(a,b)
def four(d):
 plate=F/'mighty-study-01/plate.py';others=F/'wordy-study-01/wordy.py'
 m=load(plate.parent/'v1/measurements.json')
 if sha(plate)!=m['script']:raise ValueError('MIGHTY script changed')
 subprocess.run(['sha256sum','--quiet','-c','SHA256SUMS'],cwd=others.parent,check=True)
 with tempfile.TemporaryDirectory(dir=D) as td:
  work=Path(td)
  for p in [plate,others]:
   # Preserve every drawing and checking instruction, redirect only the save.
   s=one(p.read_text(),'D=Path(__file__).resolve().parent','D=Path('+repr(str(p.parent))+')')
   if p==plate:
    before,tail=s.split('dest=D/sys.argv[1]')
    s=before+"""dest=Path(sys.argv[1])
out.save(dest/'w003-native.png',compress_level=2)
trim.save(dest/'w003.png',dpi=(300,300))
check(c.digest(dest/'w003.png')==json.loads((D/'v1/measurements.json').read_text())['outputs']['MIGHTY.png'])
"""
   else:
    s=s.split("if __name__=='__main__':")[0]
    s=one(s," p=d/(card['WORD']+'.png')"," out.save(d/(k+'-native.png'),compress_level=2)\n p=d/(k+'.png')")
    s+="\nfor k in spec:make(k,Path(sys.argv[1]))\n"
   path=work/p.name;path.write_text(s)
   a=subprocess.run([sys.executable,'-B',path,d],stdout=subprocess.PIPE,stderr=subprocess.STDOUT,text=True)
   if a.returncode:raise ValueError(a.stdout[-1800:])
  for k in ('w004','w015','w065'):
   if sha(d/(k+'.json'))!=sha(others.parent/'proof'/(k+'.json')):raise ValueError('sample ledger changed',k)
if __name__=='__main__':
 d=D/sys.argv[1]
 if d.parent!=D or not d.name.startswith('pilots'):raise ValueError(d)
 d.mkdir();four(d)
 for k in ['w003','w004','w015','w065']:print(k,sha(d/(k+'.png'))[:14])
