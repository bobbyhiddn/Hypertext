from box import *
def overlay(a,name):
 ref=I.open(D/'ref'/f'{name}.png').convert('RGBA')
 assert a.size==ref.size
 x=a.copy();x.paste(ref,(0,0),ref);return x
def checkguide(tag):
 file,size,xx,yy=sheets[tag]
 for name in [file]+(['template'] if file=='mask' else []):
  ref=I.open(D/f'ref/{name}.png').convert('RGBA')
  assert ref.size==size
  green=(19,170,75) if file=='mask' else (0,165,78)
  for axis,vals in enumerate((xx,yy)):
   for v in vals:
    count=sum(ref.getpixel((v,k) if axis==0 else (k,v))[:3]==green for k in range(20,size[1-axis]-20,6))
    assert count>48,(name,axis,v,count)
  if file=='mask':
   for x in (1480,1980,2630,2980):
    assert [r for r in range(2180,2490) if ref.getpixel((x,r))==(0,0,0,63)]==list(range(2285,2434))
   assert ref.getpixel((1411,2320))[0]>220
def do():
 proof=I.new('RGB',(2110,1030),'#e1d6c5')
 for ix,(tag,(file,size,xx,yy)) in enumerate(sheets.items()):
  checkguide(tag)
  im=pieces(tag);assert im.mode=='RGB' and im.size==size
  path=P/(('Insert-' if file=='mask' else 'Box-')+tag+'.png')
  im.save(path,compress_level=5,dpi=(300,300))
  actual=I.open(path);assert ImageChops.difference(actual,im).getbbox() is None
  panel=turn(actual.crop((xx[1],yy[1],xx[2],yy[2])),0 if file=='mask' else 270)
  panel.save(C/(tag+'.png'))
  print(path.name,path.stat().st_size,flush=True)
  marked=overlay(actual,file)
  if file=='mask':
   alt=overlay(actual,'template')
   alt.crop((1270,1563,2270,3153)).save(C/'floor-overlay.jpg',quality=97,subsampling=0)
  marked.thumbnail((1680,2130),lan)
  marked.save(C/(tag+'-checking.jpg'),quality=96,subsampling=0)
  marked.thumbnail((681,965),lan);proof.paste(marked,(13+702*ix,(1030-marked.height)//2))
 proof.save(C/'all-box.jpg',quality=95,subsampling=0)
 (C/'assembly.json').write_text(json.dumps(dict(walls=details,layouts=sheets),indent=1))
if __name__=='__main__':do()
