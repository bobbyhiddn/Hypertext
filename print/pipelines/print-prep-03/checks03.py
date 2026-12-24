"""Check saved files against the source registers and the one constant drawing."""
from plate03 import *
from register03 import tracks
def strict(z):
 g=z['geometry']
 ok((g['axis'],g['cross'],g['tab'],g['top'],g['bottom'])==(418,984,520,650,1222))
 ok(g['outline']==[list(t)for t in CONTOUR])
 ok(g['fixed'] is None and g['split']==0 and [a['verse']for a in g['lines']]==[1,3])
 safe_breaks(z['ability'])
 ok(all(i in g['breaks'] for i in g['paragraphs']))
 ok(all(l>=LEFT and r<=(TAB-20 if y>=Y0 and b<=Y1 else LEFT_EDGE)for l,y,r,b in g['marks']))
 ok(min(g['gaps'])>=4)
 ok(all(q['scale']==1 and q['count']>0 for q in z['fields']))
 ok(sorted(q['group']for q in z['fields'])==[q['group']for q in z['fields']])
 for q in z['fields']:
  x,y,r,b=q['dst']
  ok(PANE<=x<r<=RIGHT and TOP<=y<b<=BOTTOM)
  if q['group']<4:ok(b<=QB and (b<=QA or x>=TURN),'verse crossed the rail')
  else:ok(y>=NOTES and (y>=GLYPHS or x>=LEARN))
 c.fit_roles(z['fields'])
def check_rails(k,z,native,trim):
 strict(z)
 im,bg,layout,rec,fields,meta=position(k)
 # Confirm all cores and their actual positions after decoding each saved PNG.
 ok(json.loads(json.dumps(rec))==z['ability'],k,'play')
 ok(json.loads(json.dumps([q for f,q in fields]))==z['fields'],k,'registration')
 for a,q in fields:ok(v.spot(im,native,a,q['dst']),k,q['role'])
 ok(json.loads(json.dumps(spots(k,layout,native,trim)))==z['strokes'])
 before=rail_id(bg,c.cropprint(c.print_fit(bg)));observed=rail_id(native,trim)
 ok(before==observed==z['geometry']['rail_id'],k,'saved rule')
 for key,t in meta.items():ok(json.loads(json.dumps(t))==z['geometry'][key],k,key)
 old=c.cropprint(c.print_fit(im))
 compare=contrast(k,im,old,native,trim,fields)
 ok(not c.issues(compare) and json.loads(json.dumps(compare))==z['checks'][:len(fields)],k,'contrast')
 for j,b in enumerate(meta['marks']):
  src=rec[0][0]['original'] if not j else v.data['entries'][k]['observation']['body']['box']
  ok(z['checks'][len(fields)+j]==dict(role='p'+str(j),native=[c.strength(im.crop(src)),c.strength(native.crop(b))],
    print=[c.strength(old.crop(c.trimbox(src))),c.strength(trim.crop(c.trimbox(b)))],missed=0))
 for q in [(0,0,52,1391),(981,0,1024,1391)]:
  ok(native.crop(q)==im.crop(q),k,'side frame')
 ink,guard,parts=layers(k,im,bg,layout,fields,meta)
 replay=shade(bg,parts,z['levels']);c.draw(replay,layout,20);replay.paste(ink,(0,0),guard)
 ok(replay.tobytes()==native.tobytes(),k,'all rendered pixels')
