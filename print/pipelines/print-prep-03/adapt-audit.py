from pathlib import Path
old=Path('/home/cap/deliveries/hypertext/print-prep-02')
s=(old/'inspect_set.py').read_text()
def change(a,b):
 global s
 assert s.count(a)==1,a
 s=s.replace(a,b)
change("ok(seq==pinned and len(pinned)==len(reference_tiles))","ok([(t['word'],t['original'],t['mask'],t['scale'])for t in seq]==[(t['word'],t['original'],t['mask'],t['scale'])for t in pinned] and len(pinned)==len(reference_tiles))")
change(' ok([(q[\'word\'],q[\'mask\'],q[\'scale\']) for q in seq]',""" if k=='w008':
  original=ability(k)
  ok([q['mask']for q in reference_tiles]==[q['digest']for q in [original[0]]+original[1]])
  hd,ts,_=stone_words()
  ok([q['parent']for q in ts]==[f['digest']for f in original[1]for word in f['token'].split()])
  reference_tiles=[dict(word=q.get('token','ABILITY'),mask=q['digest'],scale=1.2)for q in [hd]+ts]
 ok([(q['word'],q['mask'],q['scale']) for q in seq]""")
i=s.index("  if k=='w003':",s.index('  citation='))
j=s.index('  reflines=',i)
s=s[:i]+"""  j=2*i+1
  addr,parts,_,_=verse_parts(k,j)
  exp=[v.labels(k)[j-1],addr]+parts
  act=[p for p in fs if p['group']in (j-1,j)]
  ok(citation in quote and act[1]['text']==citation and all(q['text']==quote for q in act[2:]),k,'verse')
  ok([(q['mask'],q['src'],q['text'],q['ids'])for q in act]==[(c.pixels(q['mask']),list(q['b']),q['text'],list(q.get('ids',[])))for q in exp],k,'ordered source ink',j)
  if k=='w008' and j==1:
   original=stone_verse(480)
   ok(original and ' '.join(q['text']for _,_,row in original['lines']for q,_,_ in row if q['role']!='ot-title')==quote)
   ok(z['excluded_repeat']['core']==542 and z['excluded_repeat']['authority']==rows[k]['ledger'])
   ok(not set(stone_excess()).intersection(i for r in act for i in r['ids']))
  prefix=label
"""+s[j:]
i=s.index(" if k in K:ok(idx")
j=s.index(" ok(idx['pixels']",i)
s=s[:i]+""" if k in K:
  prior=read(H/'print-prep-02/run01/checks'/(k+'.json'))
  keys=['word','mask','original','scale']
  ok([[q[p] for p in keys]for a in z['ability']for q in a]==[[q[p]for p in keys]for a in prior['ability']for q in a],k,'study type')
  ok(idx['image']!=e['proof_sha256'],k,'old sample')
 issues0,proof=proof_air(k,z['geometry'],z['fields'])
 ok(not issues0 and json.loads(json.dumps(proof))==z['spacing'],k,'air')
 check_rails(k,z,nat,tr)
"""+s[j:]
i=s.index(" if k=='w003':\n  audit")
j=s.index(" refs=",i)
s=s[:i]+""" ok(z['gain']==20 and sum(z['strokes'][1])==z['strokes'][0] and min(z['strokes'][1])>0)
 ok(len(z['checks'])==len(z['fields'])+len(z['ability']))
"""+s[j:]
s=s.replace('from edition import *','from edition import *\nfrom checks03 import check_rails')
change(" print(sums)", """ ok(sums['refs']==[273,248])
 ok(len({str(read(d/'checks'/(k+'.json'))['geometry']['rail_id'])for k in W})==1,'different divider')
 print(sums)""")
Path('inspect_set.py').write_text(s)

