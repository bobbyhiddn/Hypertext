"""Identify and independently compare every guide crop across the six proof sets."""
from catalogue import *
def probe():
 book=read(F.parent/'illustrated/fold-02/panels.json')
 c=read(MATCH/'cards.json')
 found=[]
 for panel,item in book.items():
  for q in item['images']:
   i=q['card'];k=('w' if i>0 else 'l')+f'{abs(i):03d}'
   variants={}
   for case in cases:
    ref,=[e for e in c['cases'][case] if e['id']==k]
    im=Image.open(F/ref['source']/(ref['stem']+'-native.png')).convert('RGB')
    require(pixels(im)==ref['native'])
    tile=im.crop(q['crop'])
    variants[case]=hashlib.sha256(tile.tobytes()).hexdigest()
   print(panel,k,q['crop'],len(set(variants.values())),sum(x==q['sha256'] for x in variants.values()))
   found.append(dict(panel=panel,id=k,crop=q['crop'],original=q['sha256'],checks=variants))
 require(len(found)==11)
 write(MATCH/'guide-inputs.json',found)
if __name__=='__main__':probe()
