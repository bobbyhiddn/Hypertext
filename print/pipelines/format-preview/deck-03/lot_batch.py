"""Checks on the rendered faces, including the actual positions of all joins."""
from rewards import *
from joins import diagram
def verify(k,g,v,im,out,trim,rewards,marks,areas):
 src,old=original(k);rules=edition[k]['rules']
 ensure_area(src,out,areas);ensure_trim(old,trim,areas)
 rigid(src,out,marks);guard_records(marks+rewards)
 n=rules['cards']
 require(not selected[k]['facts'])
 s=1+g/100
 words,_=assets(k)
 require([f['text'] for f in rewards]==words and all(f['scale']==s for f in rewards))
 ops=[f for f in marks if f['role'].startswith('plus-')]
 require([f['role'] for f in ops]==[f'plus-{j}' for j in range(1,n)])
 require([f['role'] for f in ops if f.get('restored')]==(['plus-4'] if k=='l019' else []))
 require([f['dst'][0] for f in ops]==sorted(set(f['dst'][0] for f in ops)))
 if k=='l019':require(ops[3]['src']==ops[0]['src'] and ops[3]['ink']==ops[0]['ink'])
 if 'captions' in lots[k][str(g)]['diagram']:
  gs=rules['recipe']['groups'];labs=[f for f in marks if f['role'].startswith('caption-')]
  require([f['text'] for f in labs]==[f['caption'] for f in gs])
  require([i for f in labs for i in range(f['slots'][0],f['slots'][1]+1)]==list(range(1,n+1)))
  # On grouped recipes the complete original slot area is locked.
  require(out.crop((92,742,940,min(f['dst'][1] for f in labs)-4)).tobytes()==im.crop((92,742,940,min(f['dst'][1] for f in labs)-4)).tobytes())
 else:
  labs=[f for f in marks if f['role'].startswith('slot-')]
  tops=[f for f in marks if f['role'].startswith('crown')]
  feet=[f for f in marks if f['role'].startswith('base')]
  require([f['text'] for f in tops]==[f['text'] for f in feet]==rules['composition'])
  require([f['text'] for f in labs]==[x for x in rules['composition'] if x!='PAIR'])
  for i,f in enumerate(tops):
   u,t,r,b=f['dst'];x,y,w,z=feet[i]['dst'];require((u,r)==(x,w))
   if i<len(labs):
    l,a,c,d=labs[i]['dst']
    require(abs((l+c)-(u+r))<=5 and a>=b+3 and d<=y-3,(k,i,'axis',l,c,u,r,a,b,d,y))
   if i:
    a,t,c,b=ops[i-1]['dst']
    require(tops[i-1]['dst'][0]+tops[i-1]['dst'][2]<2*a<2*c<u+r)
  if k=='l027':
   require(rules['composition'][-2:]==['PAIR','PAIR'] and len(labs)==5)
   bar=next(f['dst'] for f in marks if f['role']=='brace')
   title=next(f['dst'] for f in marks if f['role']=='pair')
   require(feet[4]['dst'][2]<bar[0]<title[0]<title[2]<bar[2] and bar[3]<title[1])
   for f in feet[5:]:
    u,t,r,b=f['dst'];require(bar[0]<(u+r)/2<bar[2] and b<bar[1])
 for f in marks+rewards:
  if not f.get('rigid'):require(f['scale']==s)
  for pic,fn in ((out,list),(trim,trimbox)):
   region=pic.crop(fn(f['dst']))
   lo,hi=region.getchannel('R').getextrema()
   if f['role'].startswith(('base','crown','brace')):
    src=(im if pic is out else old).crop(fn(f['src']))
    # These fine decorative rules are light gold by design. The original
    # CREATION fifth base contains no sample below red 113.
    require(hi>146 and mask(region,160).histogram()[-1]>=.8*mask(src,160).histogram()[-1]>0,k,'faded rule',f['role'])
   elif f['text']=='+':
    original_min=(im if pic is out else old).crop(fn(f['src'])).getchannel('R').getextrema()[0]
    require(lo<=max(109,original_min) and hi>146,k,g,v,f['role'],lo,hi,original_min)
   else:require(lo<110 and hi>146,k,g,v,f['role'],lo,hi)
   if f['text']=='+':
    m=mask(region,145)
    bw=m.getbbox();require(bw and bw[2]-bw[0]>=6 and bw[3]-bw[1]>=6,'join too faint')
 clear=[]
 for scale in (list,trimbox):
  for q in (rewards,marks):
   clear.append(min(gaps(scale(f['dst']),scale(p['dst'])) for i,f in enumerate(q) for p in q[:i]))
 require(min(clear)>=1,k,'plate touch',clear)
 return clear
def build(k,g,v):
 im,old=original(k);out=im.copy()
 r=reward(k,g,v,out)
 m,areas,air=diagram(im,out,k,g)
 areas+=[[47,262,984,550]]
 trim=cropprint(print_fit(out))
 separation=verify(k,g,v,im,out,trim,r,m,areas)
 return out,trim,dict(version='deck-03',card=k,gain=g,layout=v,source=edition[k],native=pixels(out),trim=pixels(trim),
  rewards=r,diagram=m,joins=sum(f['text']=='+' for f in m),areas=areas,air=air,minimum=separation,approved=False,physical=None)
def series(d,keys,save=True):
 if save:d.mkdir()
 count=0;fails=[]
 for k in keys:
  if save:original(k)[1].save(d/(k+'-original.png'),dpi=(300,300))
  for g in (15,20):
   for v in 'DEF':
    tag=f'{k}-{g}{v}'
    try:out,trim,z=build(k,g,v)
    except (AssertionError,ValueError) as e:
     fails.append((tag,str(e)));continue
    if save:
     out.save(d/(tag+'-native.png'),compress_level=2)
     trim.save(d/(tag+'.png'),dpi=(300,300),compress_level=2)
     write(d/(tag+'.json'),z)
    count+=1
 print('rendered',count,'failed',len(fails),fails[:20],flush=True)
 require(not fails)
if __name__=='__main__':
 series(Path(sys.argv[1]),sys.argv[2:] or list(lots),sys.argv[1]!='test')
