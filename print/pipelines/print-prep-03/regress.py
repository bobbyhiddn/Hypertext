"""Refuse stale masks, missing words, extra facts, altered marks, spacing and sheet defects."""
from inspect_set import *
from verify_print import pagecheck,PROOF
from copy import deepcopy
from checks03 import strict
def run():
 accepted=[]
 def reject(name,fn):
  try:fn()
  except (AssertionError,ValueError,KeyError):accepted.append(name);return
  raise ValueError('Undetected edit',name)
 directory=D/'run01'
 def card(k):return read(directory/'checks'/(k+'.json'))
 def bad(name,k,edit):
  z=card(k);edit(z)
  reject(name,lambda:text_match(k,z,reference(k)))
 bad('fourth fact','w008',lambda z:z['card']['TRIVIA_BULLETS'].append(''))
 bad('dropped fact','w008',lambda z:z['card']['TRIVIA_BULLETS'].pop())
 bad('reordered facts','w008',lambda z:z['card']['TRIVIA_BULLETS'].reverse())
 bad('alternate title lettering','w004',lambda z:z['ability'][0][0].update(mask='other'))
 bad('prior MIGHTY descender','w003',lambda z:z.update(ability=reference('w003')['tiles']))
 bad('smaller ability','w015',lambda z:z['ability'][2][0].update(scale=1.19))
 bad('last reference','w090',lambda z:next(r for r in z['fields'] if r['role'].startswith('NT2')).update(text='Luke 17:27'))
 bad('omitted diacritic','w004',lambda z:z['card'].update(GREEK='διασκορπιζω'))
 bad('lower contrast','w021',lambda z:z['checks'][0].update(print=[202,201]))
 bad('ability case','w065',lambda z:z['ability'][1][0].update(word='WRONG'))
 bad('learning dimensions','w036',lambda z:z['fields'][-1]['dst'].__setitem__(2,z['fields'][-1]['dst'][2]-1))
 bad('STONE extra word','w008',lambda z:next(r for r in z['fields'] if r['group']==1 and 'morter' in r['text']).update(text='they for morter”'))
 z=card('w008')
 next(r for r in z['fields'] if r['role']=='HEBREW')['dst'][1]-=25
 ok(proof_air('w008',z['geometry'],z['fields'])[0]);accepted.append('crowded note')
 for label,edit in [
  ('crossbar shift',lambda z:z['geometry'].update(cross=983)),
  ('moving divider',lambda z:z['geometry']['outline'][2].__setitem__(0,518)),
  ('full-width verse',lambda z:z['geometry'].update(fixed=3)),
  ('ability ornament',lambda z:z['geometry'].update(split=2)),
  ('verse left of spine',lambda z:z['fields'][0]['dst'].__setitem__(0,81)),
  ('wrong language order',lambda z:z['fields'].reverse())]:
  z=card('w023');edit(z);reject(label,lambda:strict(z))
 bad('wrong verse mask','w014',lambda z:z['fields'][2].update(mask='swap'))
 bad('dropped NAKED ink','w023',lambda z:z['fields'].pop(3))
 bad('new letter in STONE','w008',lambda z:z['ability'][1][0].update(mask='different'))
 z=card('l019');marks=deepcopy(z['diagram'])
 marks=[r for r in marks if r['role']!='plus-4']
 reject('CHORUS missing plus',lambda:lot_batch.verify('l019',20,'F',v.master('l019'),rgb(directory/'native/l019.png'),rgb(directory/'trim/l019.png'),z['rewards'],marks,z['areas']))
 pdf=D/'press01'/PROOF;raw=pdf.read_bytes()
 for a,b,l in [(b'612 30 m 756 30 l',b'612 30 m 755 30 l','short ruler'),(b'/DuplexFlipShortEdge',b'/DuplexFlipLongEdge','wrong edge'),(b'/PrintScaling /None',b'/PrintScaling /Fit ','printer scaling')]:
  ok(a in raw);reject(l,lambda:pagecheck(pdf,directory,raw.replace(a,b,1),{},{}))
 print(len(accepted),'negative controls rejected')
 write(D/'negative-checks.json',accepted)
if __name__=='__main__':run()
