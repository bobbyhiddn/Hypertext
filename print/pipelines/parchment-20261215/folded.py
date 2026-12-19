"""Restore the source PENTATEUCH detail to its guide, keeping every other PDF object intact."""
from pack import *
import base64,zlib
tool=lambda *a:subprocess.check_output([str(v)for v in a])
original=ORIG/'Hypertext-Folding-Guide-03.pdf'
def pixels(k):
 return rgb(D/f'printA/native/{k}.png' if k in W else R/src[k]['source'])
def correct():
 data=original.read_bytes()
 assert sha(data)==read(ORIG.parent/'together.json')['guide']==file_sha(ORIG.parent/'second'/original.name)
 row=read(ORIG/'cuts.json')[4]
 assert row['changes']==6 and row['card']=='l002'and row['crop']==[486,755,551,821]
 tile=pixels('l002').crop(row['crop'])
 assert sha(tile.tobytes())==row['original']
 # Re-encode only the embedded 65 x 66 sample. No write to any card.
 off=data.index(b'\n8 0 obj\n')+1
 st=data.index(b'stream\n',off)+7
 head=data[off:st]
 assert b'/Width 65' in head and b'/Height 66' in head and b'/ASCII85Decode /FlateDecode' in head
 n=int(re.search(br'/Length (\d+)',head).group(1))
 raw=zlib.decompress(base64.a85decode(data[st:st+n],adobe=True))
 assert sha(raw)==row['guide']
 assert sum(raw[j:j+3]!=tile.tobytes()[j:j+3]for j in range(0,len(raw),3))==6
 stream=base64.a85encode(zlib.compress(tile.tobytes(),9),adobe=False)+b'~>'
 head=re.sub(br'/Length \d+',b'/Length '+str(len(stream)).encode(),head)
 obj=data[:off]+head+stream+data[st+n:data.index(b'\nxref\n')+1]
 tab=data[data.index(b'\nxref\n')+1:]
 def addr(m):
  pos=int(m[1])
  if pos>=st+n:pos+=len(obj)-data.index(b'\nxref\n')-1
  assert re.match(br'[0-9]+ 0 obj\b',obj[pos:pos+18])
  return b'%010d 00000 n'%pos
 tab,count=re.subn(br'(?m)^(\d{10}) 00000 n',addr,tab)
 assert count==45
 tab=re.sub(br'startxref\n\d+',b'startxref\n'+str(len(obj)).encode(),tab)
 final=obj+tab
 if GUIDE.exists():assert final==GUIDE.read_bytes()
 else:GUIDE.write_bytes(final)
def verify():
 points=read(ORIG/'press.json')
 assert points['folded_pt']==[171,243] and points['card_pt']==[180,252] and points['trim_pt']==[684,486]
 assert points['layers']==16 and points['faces_out']==[1,4]
 assert tool('pdftotext','-layout',GUIDE,'-')==tool('pdftotext','-layout',original,'-')
 info=tool('pdfinfo',GUIDE); assert b'792 x 612 pts' in info and re.search(br'Pages:\s+4\b',info)
 for page in (1,2,3,4):
  a,b=[tool('pdfinfo','-box','-f',page,'-l',page,p)for p in (original,GUIDE)]
  assert [l for l in a.splitlines()if b'Box:' in l]==[l for l in b.splitlines()if b'Box:' in l]
 index=read(HOME/'index.json');records=read(ORIG/'cuts.json')
 with (ORIG/'abilities.csv').open()as f:sample=list(csv.DictReader(f))
 assert len(sample)==19 and len(records)==11
 for row in sample:
  k='w%03d'%int(row['Number'])
  z=read(D/f'printA/checks/{k}.json');card=z['card']
  assert index[k]['ability']==row['Printed ability']==card['ABILITY_TEXT']
  assert [card['WORD'],card['CARD_TYPE'],card['RARITY_TEXT']]==[row[u]for u in ('Name','Type','Rarity')]
  assert [int(row[u])for u in ['Lore','Context','Complexity']]==[card['STAT_'+u]for u in ['LORE','CONTEXT','COMPLEXITY']]
 with tempfile.TemporaryDirectory(dir=D)as tmp:
  folder=Path(tmp)
  tool('pdfimages',GUIDE,folder/'entry')
  verified=[]
  for r,p in zip(records,sorted(folder.glob('entry-*.ppm')),strict=True):
   k=r['card'];x,y,u,b=r['crop']
   block=pixels(k).crop(r['crop'])
   assert block.tobytes()==rgb(p).tobytes()and block.size==rgb(p).size
   box=[68+round(x*689/1024),45+round(y*1034/1536),68+round(u*689/1024),45+round(b*1034/1536)]
   if k in W:
    l,t,w,h=box
    shifts={dy for j,a,f,v,dy in read(D/'printA/placement.json')[k]['records']if max(l,j)<min(w,a)and max(t,f)<min(h,v)}
    assert len(shifts)==1
    dy=shifts.pop()
    assert rgb(D/f'printA/frame/{k}.png').crop(box).tobytes()==rgb(KIT/path(k)).crop((l,t+dy,w,h+dy)).tobytes()
   else:
    assert (KIT/path(k)).read_bytes()==(R/src[k]['print']).read_bytes()
   verified.append([k,r['crop'],sha(block.tobytes())])
  for page in range(1,5):
   for target,fn in [('original',original),('current',GUIDE)]:
    tool('pdftoppm','-r',180,'-f',page,'-l',page,'-singlefile',fn,folder/target)
   from PIL import ImageChops
   diff=ImageChops.difference(rgb(folder/'original.ppm'),rgb(folder/'current.ppm')).getbbox()
   if diff:assert page==2 and diff[2]-diff[0]<=22 and diff[3]-diff[1]<=7,(page,diff)
 print('guide',len(sample),'abilities',len(verified),'matching illustrations, text and page positions verified')
 return dict(guide=file_sha(GUIDE),original=file_sha(original),checks=verified,abilities=19,folded_pt=points['folded_pt'],physical=None)
if __name__=='__main__':
 correct();dump(HOME/'guide.json',verify())
