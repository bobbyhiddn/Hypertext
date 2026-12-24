import subprocess as sp,re
from pathlib import Path
d=Path(__file__).resolve().parent
k=d.parents[1]
for name in ['SHA256SUMS','checks/playtest-review/baseline.sha256']:
 sp.run(['sha256sum','--quiet','-c',name],cwd=k,check=True)
ts=[(i,int(t)) for i,row in enumerate((d/'timecodes.txt').read_text().splitlines()) for t in re.findall('..',row)]
assert len(ts)==2117
rows=[x for x in (k/'Playtest-review.md').read_text().splitlines() if re.match(r'^\| (\d|Dec)',x)]
assert len(rows)==29
for row in rows:
 for t in re.findall(r'\d+:\d\d',row.split('|')[1]):
  assert tuple(map(int,t.split(':'))) in ts
for f in [d/'replay.lua',k/'checks/september/teach.lua']:
 sp.run(['lua5.1',str(f)],cwd='/home/cap/Code/Hypertext-Game',check=True)
print('PASS 29 findings. Paper and human tests open.')
