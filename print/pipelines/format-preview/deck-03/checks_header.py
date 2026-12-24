from sheets import *
from difficult import verify
from audit import issues
base=home
def validate(tag,pic,k,g):
 d=home/('lots01' if k in lots else 'words01')
 im,pr=original(k)
 z=read(d/(tag+'.json'));native=img(d/(tag+'-native.png'))
 require(z['card']==k and z['layout']==tag[-1] and z['gain']==g and z['source']==edition[k] and not z['approved'] and z['physical'] is None)
 require(pixels(native)==z['native'] and pixels(pic)==z['trim']==pixels(cropprint(print_fit(native))))
 ensure_area(im,native,z['areas']);ensure_trim(pr,pic,z['areas'])
 if k.startswith('w'):
  checkroles(im,native,z['fields'])
  c=wordcopy(k)
  require(z['fields'][1]['text']==c['OT_VERSE_LINE'])
  require(min(z['gaps'])>=4 and all(q>=r for _,_,q,r in z['measured_labels']))
  placed=[a for row in z['records'] for a in row]
  require([x['index'] for x in placed]==[None,*range(len(placed)-1)] and all(x['scale']==1+g/100 for x in placed))
  require(' '.join(x['word'] for x in placed[1:])==c['ABILITY_TEXT'])
  require(not issues(z['audit']))
  trivia.verify(selected[k]['facts'],[m['text'] for m in z['fixed'] if m['role'].startswith('fact-')])
  require(pixels(pr.crop((0,705,750,1050)))==pixels(pic.crop((0,705,750,1050))))
  for el in placed:
   require(pic.crop(trimbox(el['placed'])).getchannel('R').getextrema()[0]<120)
 else:require(verify(k,g,tag[-1],im,native,pic,z['rewards'],z['diagram'],z['areas'])==z['minimum'])
 return dict(id=tag,trim=z['trim'])
