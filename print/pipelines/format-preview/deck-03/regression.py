"""Recheck the saved print images, then corrupt copies in memory to test the gates."""
from difficult import *
from collections import Counter
failures={}
def reject(label,fn):
 try:fn()
 except (AssertionError,ValueError) as e:failures[label]=str(e)[:95] or 'rejected'
 else:raise ValueError('negative test passed',label)
def unpack(k,g,v):
 folder=home/('lots01' if k in lots else 'words01')
 tag=k+'-'+str(g)+v
 z=read(folder/(tag+'.json'))
 im,pr=original(k)
 out=Image.open(folder/(tag+'-native.png')).convert('RGB')
 trim=Image.open(folder/(tag+'.png')).convert('RGB')
 require((z['card'],z['gain'],z['layout'])==(k,g,v))
 require(z['source']==edition[k] and z['approved'] is False and z['physical'] is None)
 require(pixels(out)==z['native'] and pixels(trim)==z['trim']==pixels(cropprint(print_fit(out))),tag)
 ensure_area(im,out,z['areas']);ensure_trim(pr,trim,z['areas'])
 return im,pr,out,trim,z
def lot_check(k,g,v,im,pr,out,trim,z):
 marks=z['diagram'];r=z['rewards']
 require(verify(k,g,v,im,out,trim,r,marks,z['areas'])==z['minimum'])
 require(z['joins']==edition[k]['rules']['cards']-1==sum(e['text']=='+' for e in marks))
 require(len({e['role'] for e in marks})==len(marks))
 require(all(e.get('rigid') and e['text']=='+' for e in marks if e['role'].startswith('plus-')))
def word_check(k,g,v,im,pr,out,trim,z):
 require(z['fixed']==json.loads(json.dumps(check_frozen(k,im,out,pr,trim))),'fields')
 require(not issues(z['audit']) and min(z['gaps'])>=4)
 require(all(x>=y for _,_,x,y in z['measured_labels']))
 checkroles(im,out,z['fields'])
 text=wordcopy(k)
 require(z['fields'][1]['text']==text['OT_VERSE_LINE'])
 placed=[item for line in z['records'] for item in line]
 require([item['index'] for item in placed]==[None,*range(len(placed)-1)] and all(item['scale']==1+g/100 for item in placed))
 require(' '.join(item['word'] for item in placed[1:])==text['ABILITY_TEXT'])
 require(pixels(pr.crop((0,705,750,1050)))==pixels(trim.crop((0,705,750,1050))))
 require(all(p>=t for _,a,b in z['air'] for t,p in zip(a,b,strict=True)))
def guards():
 for k in ['l019','l027']:
  im,pr,out,trim,z=unpack(k,20,'F')
  def test(a=z,n=out,t=trim):lot_check(k,20,'F',im,pr,n,t,a)
  test()
  def role(obj,name):return next(item for item in obj['diagram'] if item['role']==name)
  if k=='l019':
   a=deepcopy(z);a['diagram'].remove(role(a,'plus-4'))
   reject('missing fourth join',lambda:test(a))
   a=deepcopy(z);role(a,'plus-4')['restored']=False
   reject('uncredited sign',lambda:test(a))
   p=role(z,'plus-4');t=trim.copy();t.paste((255,245,210),tuple(trimbox(p['dst'])))
   reject('invisible join on trim',lambda:test(t=t))
   a=deepcopy(z);a['rewards'][0]['text']='!'
   reject('reward mismatch',lambda:test(a))
  else:
   b=role(z,'brace')['dst'];n=out.copy();n.paste((255,250,235),tuple(b))
   reject('erased pair brace',lambda:test(n=n))
   a=deepcopy(z);role(a,'pair')['dst']=role(a,'plus-3')['dst']
   reject('pair over sign',lambda:test(a))
   a=deepcopy(z);role(a,'pair')['scale']=1.15
   reject('smaller caption',lambda:test(a))
 for k in ('w013','w023'):
  im,pr,out,trim,z=unpack(k,20,'E')
  def test(a=z,n=out,t=trim):word_check(k,20,'E',im,pr,n,t,a)
  test()
  n=out.copy();n.paste((255,255,255),(103,1070,430,1190))
  reject(k+' erased language',lambda:test(n=n))
  t=trim.copy();t.paste((255,255,255),(102,876,515,905))
  reject(k+' clipped facts',lambda:test(t=t))
  a=deepcopy(z);a['records'][-1][-1]['word']=''
  reject(k+' lost ending',lambda:test(a))
  a=deepcopy(z);a['gaps'][0]=0
  reject(k+' collapsed leading',lambda:test(a))
  facts=selected[k]['facts']
  reject(k+' reordered facts',lambda:trivia.verify(facts,facts[::-1]))
  reject(k+' fourth fact',lambda:trivia.verify(facts,facts+['extra']))
  n=out.copy();n.paste((255,255,255),(330,177,480,323))
  reject(k+' changed art',lambda:ensure_area(im,n,z['areas']))
def run():
 guards()
 require(len(failures)==21,failures)
 print('rejected',len(failures),flush=True)
 results={}
 for g in (15,20):
  for v in 'DEF':
   joins=0;votes=Counter();clear=[]
   for k in sorted(lots):
    u=unpack(k,g,v);lot_check(k,g,v,*u)
    z=u[-1];joins+=z['joins'];clear.append(min(z['minimum']))
    votes.update(f['role'].split('-')[0] for f in z['diagram'] if f.get('restored'))
   require(joins==140 and votes=={'plus':1})
   for k in ['w013','w023']:word_check(k,g,v,*unpack(k,g,v))
   k=str(g)+v
   results[k]=dict(joins=joins,lots=len(lots),words=2,minimum_across_native_and_trim=min(clear))
   print(k,results[k],flush=True)
 receipt=read(home/'receipt.json')
 require(receipt['delivered'] and receipt['persisted'] and len(receipt['attachments'])==2)
 for a in receipt['attachments']:
  p=Path(a['original_path'])
  require(p.parent==home/'pages01' and a['persisted'] and a['state']=='delivered')
  require(a['sha256']==digest(p) and a['size_bytes']==p.stat().st_size and p.name in read(home/'verification.json')['pdf'])
 write(home/'checks/regression.json',dict(controls=failures,sets=results))
if __name__=='__main__':run()
