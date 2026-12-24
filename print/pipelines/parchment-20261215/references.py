"""Replay the four historical studies without allowing their scripts to touch the originals."""
from pathlib import Path
import json,sys,os
from PIL import Image,ImageChops
D=Path(__file__).resolve().parent
P=D.parent;F=P/'format-preview'
def proof(folder,script,insert,show=False):
 s=(folder/script).read_text()
 for old,new in insert:
  assert s.count(old)==1,old
  s=s.replace(old,new)
 if show:print(s[-600:])
 env={'__name__':'__main__','__file__':str(folder/script)}
 exec(compile(s,str(folder/script),'exec'),env)
 return env
def check(dest):
 for k,name in [('w003','MIGHTY'),('w004','SCATTER'),('w065','PELEG'),('w015','SPEAK')]:
  ref=P/'restored-20261215'/'Word-references'/(name+'.png')
  master=Image.open(dest/(k+'.png'))
  assert master.size==(1024,1536)
  im=master.crop((0,0,1024,1536)).resize((689,1034),Image.Resampling.LANCZOS)
  assert ImageChops.difference(Image.open(ref).crop((31,8,720,1042)),im).getbbox() is None
  print(k,name,'full 689 x 1034 inset equal to retained sample')
if __name__=='__main__':
 dest=D/sys.argv[1]; dest.mkdir()
 # The study scripts both accept an absolute output directory. Capture each native canvas as well.
 sys.argv[1]=str(dest/'mighty')
 a=proof(F/'mighty-study-01','plate.py',[])
 a['out'].save(dest/'w003.png')
 sys.argv[1]=str(dest/'others')
 proof(F/'wordy-study-01','wordy.py',[("tr.save(p,dpi=(300,300))","out.save(d.parent/(k+'.png'));tr.save(p,dpi=(300,300))")])
 check(dest)
 for ref in (P/'restored-20261215'/'Word-references').glob('*.png'):
  study=dest/('mighty' if ref.stem=='MIGHTY'else 'others')/ref.name
  assert study.read_bytes()==ref.read_bytes()
 print('four exact PNG files')
