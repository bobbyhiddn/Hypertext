from word_edges import *
import shutil
R=Path('/home/cap/Code/Hypertext/.worktrees/christmas-2026')
cards={('w' if r['deck']=='cards' else 'l')+('%03d'%r['id']):r for r in read(D.parent/'christmas-2026/checks/deck.json')}
def make(job):
 root,dest,k=job
 try:
  rec=cards[k];src=R/rec['print'];dst=dest/(k+'.png')
  assert sha(src.read_bytes())==rec['print_sha256']
  if k.startswith('l')or k=='w000':
   shutil.copyfile(src,dst)
   assert dst.read_bytes()==src.read_bytes()
   im=Image.open(dst)
   assert im.mode=='RGB'and im.size==(825,1125)and im.format=='PNG'
   return k,dict(original=rec['print_sha256'],pixels=sha(im.tobytes()))
  ledger=read(root/'checks'/(k+'.json'))
  f=root/'frame'/(k+'.png')
  assert sha(f.read_bytes())==ledger['frame_digest'] and ledger['gain']==20
  im=Image.open(f)
  fixed,info=render(k,im)
  fixed.save(dst,dpi=(300,300),compress_level=3)
  assert Image.open(dst).tobytes()==fixed.tobytes()
  info.update(pixels=sha(fixed.tobytes()),source=sha(im.tobytes()))
  prob=scan((dest,k,info,root/'frame'));assert not prob,(k,prob)
  if 'exact_control' in ledger['geometry']:
   f=D.parent/'restored-20261215/Word-references'/(rec['label']+'.png')
   assert sha(f.read_bytes())==ledger['geometry']['exact_control']
   assert fixed.crop((37,472,787,1007)).tobytes()==Image.open(f).crop((0,435,750,970)).tobytes()
  return k,info
 except Exception:
  import traceback
  return k,traceback.format_exc()[-650:]
if __name__=='__main__':
 root=D/sys.argv[1];out=root/'export';out.mkdir()
 with ProcessPoolExecutor(max_workers=5)as pool:r=dict(pool.map(make,[(root,out,k)for k in sorted(cards)]))
 fail={k:v for k,v in r.items()if isinstance(v,str)}
 (root/'placement.json').write_text(json.dumps(r,sort_keys=True,indent=1)+'\n')
 print('Margin scan',len(r),'original copies',sum('original' in z for z in r.values()),'held',len(fail),list(fail));print(*list(fail.values())[:2])
 assert not fail
