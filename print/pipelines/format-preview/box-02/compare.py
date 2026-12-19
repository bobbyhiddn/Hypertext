from pages import *
from audit import audit,issues,trimbox
from learn import checkroles,check_ink
def validate(tag,trim,k,g):
 z=read(d/(tag+'.json'));n=img(d/(tag+'-native.png'))
 require(z['card']==k and z['gain']==g and z['layout']==tag[-1] and z['source']==edition[k])
 require(not z['approved'] and z['physical'] is None)
 require(pixels(n)==z['native'] and pixels(trim)==z['trim']==pixels(cropprint(print_fit(n))),tag)
 im,orig,ref,c=load(k)
 require([list(ImageChops.difference(a,b).getbbox()) for a,b in ((im,n),(orig,trim))]==z['changes'])
 require(pixels(orig)==pixels(img(d/(k+'-original.png'))))
 require(audit(k,g,tag[-1],n,trim,z)==z['audit'] and not issues(z['audit']))
 gaps=[]
 def compare(name,observed,prior):require(observed>=prior,tag,name,observed,prior);gaps.append([name,observed,prior])
 def lookup(data,key):return next(f for f in data['fields'] if f['role']==key)
 if c:
  a,clear=check_ink(k,im,n,c,z['fields'])
  require(clear==z['below_trivia'] and len(a)==3 and min(z['gaps'])>=4)
  placed=[q for line in z['tiles'] for q in line]
  require([q['index'] for q in placed]==[None,*range(len(placed)-1)])
  require(' '.join(q['word'] for q in placed[1:])==c['ABILITY_TEXT'])
  require(all(t['scale']==1+g/100 for t in placed))
  for f in z['fields']:
   if not f['role'].startswith(('ot','nt')):require(f['dst']==f['src']==lookup(ref,f['role'])['src'])
  for fn,scale in ((list,'native'),(trimbox,'print')):
   def origbox(key):return fn(lookup(ref,key)['src'])
   def target(key):return fn(lookup(z,key)['dst'])
   for p in ('ot','nt'):
    parts=[f for f in z['fields'] if f['role'].startswith(p) and not f['role'].endswith('heading')]
    require(' '.join(f['text'] for f in parts)==c[p.upper()+'_VERSE_LINE'])
    start=origbox('ot-1' if p=='ot' and k=='w008' else p)
    oldgap=start[1]-origbox(p+'-heading')[3]
    head=target(p+'-heading');addr=target(p+'-reference')
    compare(scale+p+' side',addr[0]-head[2],oldgap)
    compare(scale+p+' text',target(p+'-1')[1]-max(head[3],addr[3]),oldgap)
    rs=[fn(f['dst']) for f in parts[1:]]
    prior={'w003':(861,861),'w004':(857,864),'w008':(862,864)}[k] if p=='ot' else (825,829)
    for a,b in pairwise(rs):
     compare(scale+p+' line',b[1]-a[3],fn([0,prior[1],1,prior[1]])[1]-fn([0,prior[0],1,prior[0]])[1])
   left=[fn(f['dst']) for f in z['fields'] if f['role'].startswith('ot')]
   right=[fn(f['dst']) for f in z['fields'] if f['role'].startswith('nt')]
   compare(scale+' cross',min(r[0] for r in right)-max(r[2] for r in left),origbox('nt-heading')[1]-origbox('ot-2' if k=='w008' else 'ot')[3])
   last=max(r[3] for r in left+right)
   compare(scale+' script',target('left-heading')[1]-last,origbox('left-heading')[1]-origbox('nt')[3])
   for p in ('left','right'):
    for q,u in pairwise([p+'-'+name for name in ('heading','script','translit','refs')]+['notes-heading','trivia']):
     compare(scale+' '+q,target(u)[1]-target(q)[3],origbox(u)[1]-origbox(q)[3])
  # Read final ink at each word or phrase, not just its metadata.
  for tok in placed:
   l,t,r,b=trimbox(tok['placed'])
   require(trim.crop((l,t,r,b)).getchannel('R').getextrema()[0]<120,tag,tok['word'])
 else:
  diag=[f for f in z['fields'] if f['role'].startswith(('slot','plus'))]
  require([f['text'] for f in diag]==['NOUN','+','VERB','+','ADJECTIVE','+','NAME','+','TITLE'])
  require(not z['three_facts'] and z['rules']==edition[k]['rules'])
  for f in z['fields'][:-8]:
   require(f['scale']==(1 if f['text']=='+' else 1+g/100))
   lo,hi=trim.crop(trimbox(f['dst'])).getchannel('R').getextrema()
   require(lo<105 and hi>151,f['role'])
  for f in z['fields'][-8:]:require(f['src']==f['dst'])
  require(' '.join(q['text'] for q in z['fields'][:-17])=='CHAPTER VALUE: 8 POINTS PORTION VALUE: 1/2 LETTERS')
 return dict(tag=tag,trim=z['trim'],gaps=gaps,contrast=z['audit'],facts=len(z['three_facts']))
