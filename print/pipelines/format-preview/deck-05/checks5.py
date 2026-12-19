"""Reopen every card in each twin. Independent content and print assertions plus exact replay."""
from deck5 import *
from borrowed5 import placed5
from copy import deepcopy
def check5(k,g,v,im,tr,z,fresh):
 require((k,g,v)==(z['card'],z['gain'],z['layout']))
 require(z['approved'] is False and z['physical'] is None and z['source']==edition[k])
 require(z['version']=='deck-05' and z['areas']==[[53,635,981,1033]])
 native,pr=original(k)
 ensure_area(native,im,z['areas']);ensure_trim(pr,tr,z['areas'])
 require(not z['held'] and not issues(z['audit']))
 require(z['fixed']==plain5(draw_fixed(k,native,pr,im,tr)))
 require(z['breaks']==plain5(compose(k)[3]))
 require(z['registration']==spot5(k,im,tr,z))
 require(z['contacts']==plain5(compose(k)[2]))
 for c in z['contacts']:
  require(c['overlap']>=.87 and c['coverage']>=.87 and min(a['fraction'] for a in c['matches'])>=.8)
  for m in c['matches']:
   require(m['glyph'] in m['from_word'] and m['glyph'] in m['to_word'])
   require(m['from_word']==wordcopy(m['card'])['ABILITY_TEXT'].split()[m['origin']])
   require(m['to_word']==wordcopy(k)['ABILITY_TEXT'].split()[m['token']])
 check_ink4(k,g,z,tr)
 require(all(all(a>=b for a,b in zip(row['placed'],row['required'],strict=True)) for row in z['spacing']))
 require(len(z['fixed']['facts'])==3)
 require(z['trim']==pixels(tr)==pixels(cropprint(print_fit(im))) and z['native']==pixels(im))
 if k=='w057':
  baseline=read(PRIOR4/'cards01'/f'{k}-{g}{v}.json')
  require((z['trim']==baseline['trim'])==(v!='D'))
  if v=='D':require(z['reading'][0][-1]=='add two cards from Sheol to your hand.')
 if k=='w052':require(len(z['registration']['dot'])==2)
 require(fresh==z,k,g,v,'replay')
def checkcard5(k):
 d=BASE5/'cards01'
 require(pixels(Image.open(d/(k+'-original.png')))==pixels(original(k)[1]))
 stats={};neg=[]
 for g in [15,20]:
  for v in 'DEF':
   tag=f'{k}-{g}{v}'
   im,tr=[Image.open(d/(tag+s)).convert('RGB') for s in ['-native.png','.png']]
   z=read(d/(tag+'.json'))
   fresh=render5(k,g,v)[2]
   check5(k,g,v,im,tr,z,fresh)
   stats[tag]=dict(air=min(z['gaps']),regions=len(z['fields']),samples=sum(q[1] for q in z['registration']['opaque']),
                   contacts=len(z['contacts']),dots=z['registration'].get('dot',[]))
   if g!=20 or v!='F':continue
   def test(label,corrupt):
    a,b,r=im.copy(),tr.copy(),deepcopy(z);corrupt(a,b,r)
    try:check5(k,g,v,a,b,r,fresh)
    except (ValueError,AssertionError):neg.append([k,label])
    else:raise AssertionError((k,label))
   test('fourth fact',lambda a,b,r:r['fixed']['facts'].append('extra'))
   test('wrong script',lambda a,b,r:a.paste('white',(182,1090,400,1200)))
   test('lost body',lambda a,b,r:b.paste('white',(100,470,641,554)))
   test('wrong scale',lambda a,b,r:r['records'][0][0].update(scale=1))
   test('reference',lambda a,b,r:r['fields'][1].update(text='absent'))
   test('air',lambda a,b,r:r['spacing'][0]['placed'].__setitem__(0,-1))
   if z['contacts']:test('donor',lambda a,b,r:r['contacts'][0]['matches'][0].update(glyph='X'))
   if k=='w052':test('lost dot',lambda a,b,r:r['registration']['dot'].pop())
 return stats,neg
def twins5(name,n):
 a,b=[{p.name:digest(p) for p in (BASE5/(name+i)).iterdir()} for i in ['01','02']]
 require(a==b and len(a)==n)
 return a
if __name__=='__main__':
 ff=twins5('cards',267)
 keys={f'{k}-{g}{v}' for k in cohort5 for g in (15,20) for v in 'DEF'}
 log=read(BASE5/'cards01/results.json')
 require(not log['bad'] and {a[0] for a in log['good']}==keys)
 with ProcessPoolExecutor(max_workers=4) as pool:rows=list(pool.map(checkcard5,cohort5))
 records={k:v for r,n in rows for k,v in r.items()}
 neg=[z for r,n in rows for z in n]
 require(set(records)==keys and len(neg)==96 and digest(BASE5/'in-card.json').startswith('11d925cdc71500e1'))
 print('checked',len(records),'negatives',len(neg),'minimum gap',min(v['air'] for v in records.values()),
  'regions',sum(v['regions'] for v in records.values()),'opaque pixels',sum(v['samples'] for v in records.values()))
 write(BASE5/'regression.json',dict(checked=records,blocked=neg,files=ff))
