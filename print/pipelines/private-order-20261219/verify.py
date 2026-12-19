"""Match a file obtained via the editor's Download button. No network or browser internals."""
import hashlib,io,struct,os,json
from PIL import Image,ImageOps
from ledger import current,log,now,sha,KIT,HERE,Path
def pixels(im):
 if im.format not in ('PNG','JPEG','WEBP') or im.width*im.height>18000000 or getattr(im,'n_frames',1)!=1:raise ValueError('unexpected image')
 im.load()
 exif=im.getexif()
 if exif.get(274,1)!=1:raise ValueError('non-upright orientation tag')
 rgba=im.convert('RGBA')
 return hashlib.sha256(struct.pack('>II',*im.size)+rgba.tobytes()).hexdigest()
def compare(row,blob):
 digest=hashlib.sha256(blob).hexdigest()
 if digest==row['digest']:return 'identical file'
 with Image.open(io.BytesIO(blob)) as downloaded:
  if '%dx%d'%downloaded.size!=row['dimensions']:return 'different dimensions'
  actual=pixels(downloaded)
  actual_profile=downloaded.info.get('icc_profile')
 with Image.open(KIT/row['expected']) as expected:
  if actual!=pixels(expected):return 'different pixels'
  if actual_profile!=expected.info.get('icc_profile'):return 'same pixels, inspect color profile'
 return 'identical pixels'
def capture(data,key,download,path_in_editor,phase):
 assert phase in ('original','reopened') and key in data
 r=data[key]
 assert r['editor_path']==path_in_editor
 p=Path(download)
 assert p.parent==Path('/home/cap/Downloads') and p.is_file() and p==p.resolve()
 assert p.suffix.lower() in ('.png','.jpg','.jpeg','.webp')
 assert 0<p.stat().st_size<75000000
 blob=p.read_bytes()
 with Image.open(io.BytesIO(blob)) as im:
  if im.format not in ('PNG','JPEG','WEBP') or im.width*im.height>18000000:raise ValueError('unexpected download')
  im.verify()
 digest=hashlib.sha256(blob).hexdigest()
 result=compare(r,blob)
 evidence=HERE/phase/(key+'-'+digest[:16]+p.suffix.lower())
 evidence.parent.mkdir(mode=0o700,exist_ok=True)
 if not evidence.exists():
  with evidence.open('xb') as f:f.write(blob)
 assert evidence.read_bytes()==blob
 status=phase+' '+result
 log(key,status=status,evidence=str(evidence.relative_to(HERE)),saved_sha256=digest,source=path_in_editor,field=r['field'],editor_name=r['editor_name'])
 print(key,status,flush=True)
 return result
def test():
 data=current()
 for key in ('W001','L002','W-back','L-back','Learn-face','Table-back','Box-top','Insert-outside','G18-back','Rings-face','Rings-back'):
  r=data[key]
  assert compare(r,(KIT/r['expected']).read_bytes())=='identical file'
 r=data['G01-face']
 blob=(KIT/r['expected']).read_bytes()
 with Image.open(io.BytesIO(blob)) as im:
  im=im.convert('RGBA')
  def encoded():
   out=io.BytesIO()
   im.save(out,'PNG',compress_level=1)
   return out.getvalue()
  assert compare(r,encoded()) in ('identical file','identical pixels')
  pixel=im.getpixel((127,127))
  im.putpixel((127,127),(pixel[0]^1,)+pixel[1:])
  assert compare(r,encoded())=='different pixels'
 assert compare(data['W001'],blob)=='different dimensions'
 assert compare(data['W-back'],(KIT/data['L-back']['expected']).read_bytes())=='different pixels'
 print('Compared reference data only. Checked exact bytes, RGBA re-encoding, single pixel change, dimensions and switched backs.')
if __name__=='__main__':test()
