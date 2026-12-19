"""Export measurements only. Never change the edition or overwrite a review anchor."""
from common import *
def normalized(z):
 if isinstance(z,dict):return {k:normalized(v) for k,v in z.items()}
 if isinstance(z,list):return list(map(normalized,z))
 if isinstance(z,float):return round(z,5)
 return z

def line_counts(z):
 # Output only widths, origins and line breaks. No cutouts or glyphs.
 byline=[]
 for run in z['runs']:
  if len(run)==8:j,src,l,t,r,b,x,y=run
  else:
   src,l,t,r,b,x,y=run
   j=len(byline) if not byline or y>byline[-1][0][1]+16 else len(byline)-1
  if j==len(byline):byline.append([])
  assert j==len(byline)-1
  byline[j].append([x,y,src,r])
 assert len(byline)==len(z['widths']),(byline,z)
 for items,w in zip(byline,z['widths']):
  assert abs(items[0][0]-(518-w/2))<.0001 and all(a[0]<b[0] for a,b in zip(items,items[1:]))
 return [dict(begin_x=seq[0][0],top_y=min(r[1] for r in seq),end_at_source_line=seq[-1][2]+1,
   source_right_exclusive=seq[-1][3]) for seq in byline]

def word(k,n,z):
 assert z['available']-z['need']==z['spare']
 p=dict(scope=z['mode'],need=z['need'],available=z['available'],remaining=z['spare'],
        grow_heading_to=z['heading_h']*(1+n/100),max_width=878,center_x=518,widths=z['widths'],
        closest_rows=min(z['air']) if 'air' in z else z.get('minimum_air',4))
 if z.get('text'):
  assert ' '.join(z['text'])==content(k)
  p.update(lines=z['text'],gap_before_gain=z['gaps'])
 if z['spare']<0:
  p.update(blocked=True)
  return p
 p.update(blocked=False,y_bounds=z['area'],heading_top=z['heading_y'])
 if 'baselines' in z:p['baselines']=z['baselines']
 else:p['line_boundaries']=line_counts(z)
 gaps=defaultdict(int)
 for region,l,r,col in z['reclaim']:
  if region=='languages':region+=' left' if col[0][0]<497 else ' right'
  gaps[region]+=r-l
 assert sum(gaps.values())-gaps.get('languages left',0)==p['need']
 assert gaps.get('languages left')==gaps.get('languages right')
 p['vertical_spacing_used']=dict(gaps)
 return p

def lot(k,n,z):
 d=z['diagram'];r=z['ribbon']
 stripe={a:r[a] for a in ('inner_span','notch','tail','rail','outline','navy','side','line_widths','height')}
 p=dict(scope='diagram',blocked=bool(z['missing']),ribbon_trim_px=stripe,
        slots=edition[k]['rules']['cards'],restore_at_4_5=bool(z['missing']),sign_air=d['sign_air'])
 if 'center_x' in d:
  for name in ('origin_x','center_x','center_y','move_y','label_widths','sign_x','sign_widths','height',
       'vertical_air','corner_air','side_air','icon_bounds','lower_bounds','pair'):
   if name in d:p[name]=d[name]
  assert len(d['center_x'])==p['slots']==len(d['sign_x'])+1
 else:
  p.update(captions=d['captions'],fixed_slots=d['slots'],braces=d['braces'],sign_x=[a[0] for a in d['observed']])
 return p

def build():
 A=read(here/'words.json');B=read(here/'lot-checks.json')
 index={}
 for k,master in sorted(edition.items()):
  if master['role']=='back':continue
  for n in (15,20):
   tag=f'{k}-{n}';path=ref/'run-01'/tag
   row=read(path/'source-receipt.json')
   assert row['id']==k and row['gain']==n and row['source_sha256']==master['source_sha256']
   record=word(k,n,A[k][str(n)]) if k in A else lot(k,n,B[k][str(n)])
   index[tag]=dict(measurements=normalized(record),source=master['source_sha256'],
      template=master['template'],receipt=hashfile(path/'source-receipt.json'),
      layout=hashfile(path/'layout.txt'),references=hashfile(path/'reference-pack.json'))
 assert len(index)==240
 payload=json.dumps(index,sort_keys=True,separators=(',',':'),ensure_ascii=False,allow_nan=False)+'\n'
 return payload.encode()
if __name__=='__main__':
 data=build()
 target=ref/'review/operator_review/ppaug-046-offline/limits.json'
 if target.exists():assert target.read_bytes()==data
 else:
  with target.open('xb') as f:f.write(data)
 print('240 geometry records',len(data))
