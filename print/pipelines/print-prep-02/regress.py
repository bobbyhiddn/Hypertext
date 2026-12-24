"""Refuse stale masks, missing words, extra facts, altered marks, spacing and sheet defects."""
from inspect_set import *
from verify_print import pagecheck,PROOF
from copy import deepcopy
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
 bad('STONE extra word','w008',lambda z:next(r for r in z['fields'] if r['text']=='for morter”').update(text='they for morter”'))
 z=card('w008')
 next(r for r in z['fields'] if r['role']=='HEBREW')['dst'][1]-=12
 ok(proof_air('w008',z['geometry'],z['fields'])[0]);accepted.append('crowded note')
 z=card('l019');marks=deepcopy(z['diagram'])
 marks=[r for r in marks if r['role']!='plus-4']
 reject('CHORUS missing plus',lambda:lot_batch.verify('l019',20,'F',v.master('l019'),rgb(directory/'native/l019.png'),rgb(directory/'trim/l019.png'),z['rewards'],marks,z['areas']))
 pdf=D/'press01'/PROOF;raw=pdf.read_bytes()
 for a,b,l in [(b'612 30 m 756 30 l',b'612 30 m 755 30 l','short ruler'),(b'/DuplexFlipShortEdge',b'/DuplexFlipLongEdge','wrong edge'),(b'/PrintScaling /None',b'/PrintScaling /Fit ','printer scaling')]:
  ok(a in raw);reject(l,lambda:pagecheck(pdf,directory,raw.replace(a,b,1),{},{}))
 print(len(accepted),'negative controls rejected')
 write(D/'negative-checks.json',accepted)
if __name__=='__main__':run()
