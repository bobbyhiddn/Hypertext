"""Only local, already available bytes. No checkout, smudge, fetch or reference changes."""
from originals import *
import subprocess, re
def git(*args):
 p=subprocess.run(['git',*args],cwd=repo,capture_output=True)
 assert not p.returncode,p.stderr
 return p.stdout
gitdir=Path(git('rev-parse','--git-common-dir').decode().strip()).resolve()
assert gitdir.is_relative_to('/home/cap')
def read_blob(obj):
 data=git('cat-file','blob',obj)
 if data[:8]==b'version ':
  h=re.search(br'sha256:([0-9a-f]{64})',data)[1].decode()
  path=gitdir/'lfs'/'objects'/h[:2]/h[2:4]/h
  if not path.is_file():return h,None
  data=path.read_bytes()
  assert sha256(data).hexdigest()==h
 return sha256(data).hexdigest(),data
def candidates(k):
 p=Path(cards[k]['source'])
 found=set()
 for commit in git('log','--all','--format=%H','--',str(p)).decode().splitlines():
  if not git('ls-tree',commit,'--',str(p)):continue
  h,raw=read_blob(commit+':'+str(p))
  if h not in found:
   found.add(h);yield commit[:10],str(p),h,raw
 for path in sorted((repo/p.parent/'reference-inputs').glob('*.png')) if k[0]=='w' else [repo/'series/2026-Q1-dev/lots/19-chorus/outputs/lot_1024x1536.png']:
  if not path.is_file():continue
  h,raw=read_blob('HEAD:'+str(path.relative_to(repo)))
  if h not in found:
   found.add(h);yield 'reference',str(path.relative_to(repo)),h,raw
def run():
 rows=[];compare=[];ct=Counter()
 for k in exceptions()+['l019']:
  im=get(k,True)
  box=(69,682,966,775) if k[0]=='w' else (100,744,925,908)
  for src,path,h,raw in candidates(k):
   if h==cards[k]['source_sha256']:status='current'
   elif raw is None:status='not cached'
   else:
    m=Image.open(io.BytesIO(raw)).convert('RGB')
    if m.size!=im.size:status='other size'
    else:
     a=m.crop(box);b=im.crop(box)
     if ImageChops.difference(a,b).getbbox() is None:status='identical band'
     else:
      diff=ImageChops.difference(a.convert('L'),b.convert('L'))
      pixels=sum(diff.histogram()[25:])
      status='minor changes' if pixels<120 else 'different'
      compare.append((k,src,a,pixels))
   rows.append([k,src,path,h,status]);ct[status]+=1
 with open('history.csv','w') as fo:
  w=csv.writer(fo);w.writerow(['id','version','file','sha256','play_section']);w.writerows(rows)
 for i in range(0,len(compare),18):
  pic=Image.new('RGB',(1824,9*174),'#fffced')
  for j,(k,rev,a,pixels) in enumerate(compare[i:i+18]):
   x=j//9*912;y=j%9*174
   ImageDraw.Draw(pic).text((x+7,y+1),f'{k}   {rev}   {pixels}',fill='black')
   pic.paste(a,(x+6,y+15))
  pic.save('previous-%02d.png'%(i//18))
 print('History',ct,'different images',[(k,rev,pixels) for k,rev,_,pixels in compare])
 for k in exceptions()+['l019']:
  print(k,','.join(f'{r[1]} {r[-1]}' for r in rows if r[0]==k and r[-1] not in ('current','identical band')))
if __name__=='__main__':run()
