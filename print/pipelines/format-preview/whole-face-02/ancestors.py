"""Local content only. Historical evidence cannot replace current lettering."""
from common import *
from lineage import git,read_blob,candidates
def evidence():
 found=[]
 for k in sorted(prior16):
  folder=Path(edition[k]['source']).parents[1].name
  key='docs/evidence/deterministic-reconstruction/canonical-card-renders/'+folder+'.png'
  archive=list(candidates(k))
  for commit in git('log','--all','--format=%H','--',key).decode().splitlines():
   if git('ls-tree',commit,'--',key):
    h,dat=read_blob(commit+':'+key)
    archive.append((commit[:10],key,h,dat))
  original=source(k);bbx=(69,682,966,775)
  used=set()
  for tag,path,h,dat in archive:
   if h in used:continue
   used.add(h)
   record=dict(id=k,version=tag,path=path,sha256=h)
   if dat is None:status='uncached'
   else:
    pic=Image.open(io.BytesIO(dat)).convert('RGB')
    record['dimensions']=list(pic.size)
    if h==edition[k]['source_sha256']:status='original'
    elif pic.size!=original.size:status='different size'
    else:
     a=pic.crop(bbx);b=original.crop(bbx)
     delta=ImageChops.difference(a,b)
     record['same_band']=delta.getbbox() is None
     if record['same_band']:status='same contacts'
     else:
      record['changed_pixels']=sum(delta.convert('L').histogram()[15:])
      overlap=read_lines(k,original)[0]['cross']
      if k=='w052':overlap=[[247,691,273,741]]
      if k=='w054':overlap=[[794,693,821,742],[71,775,73,777]]
      record['changes_at_contacts']=[sum(ImageChops.difference(pic.crop(box),original.crop(box)).convert('L').histogram()[15:]) for box in overlap]
      status='different band'
   found.append({**record,'observation':status,'substitute_allowed':False})
 assert len([r for r in found if r['observation']=='original'])==16
 save(here/'ancestors.json',found)
 print('distinct by face',len(found),Counter(row['observation'] for row in found))
 print('historical comparison',[(r['id'],r.get('changed_pixels'),r.get('changes_at_contacts')) for r in found if r['path'].startswith('docs/')])
if __name__=='__main__':evidence()
