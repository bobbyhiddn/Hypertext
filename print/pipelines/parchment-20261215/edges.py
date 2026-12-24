"""Check every close pair on the actual coloured type. Retain bounding boxes for audit."""
from intent import *
def ink_gap(pic,x,y,threshold):
 # Return a lower bound if the closest pair lies outside the 12 px neighbourhood.
 def pixels(a,b):
  l,t,r,d=a
  bounds=(max(l,b[0]-12),max(t,b[1]-12),min(r,b[2]+12),min(d,b[3]+12))
  assert bounds[0]<bounds[2] and bounds[1]<bounds[3]
  rr=pic.getchannel('R').crop(bounds)
  return [(i%rr.width+bounds[0],i//rr.width+bounds[1])for i,u in enumerate(rr.tobytes())if u<threshold]
 A=pixels(x,y);B=pixels(y,x)
 return min([12]+[max(abs(i-u),abs(j-v))-1 for i,j in A for u,v in B])
def measurements(z,im,tr):
 records=[]
 for tag,fn,pic,limit in [('native',list,im,4),('paper',c.trimbox,tr,2)]:
  for i,a in enumerate(z['fields']):
   for r in z['fields'][:i]:
    x=fn(a['dst']);y=fn(r['dst']);d=v.gaps(x,y)
    if d>limit+1:continue
    assert d>=2
    ink=ink_gap(pic,x,y,142)
    assert ink>=limit,(tag,a['role'],r['role'],d,ink)
    records.append([tag,r['role'],a['role'],d,ink])
 return records
def isolated(k,im,old,out,tr,roles):
 # wordy.py's slash test. A rectangle includes ink owned by the other half of
 # the heading. Verify both masks exhaust the heading before separating them.
 hh=[(a,r)for a,r in roles if r['role']in ('heading0','heading1')]
 if not hh:return reg.contrast(k,im,old,out,tr,roles)
 assert len(hh)==2
 target=q.language(k,im)[2]
 union=Image.new('L',im.size);expected=union.copy()
 expected.paste(target['mask'],tuple(target['b']))
 for a,r in hh:
  assert v.spot(im,out,a,r['dst']) and not ImageChops.multiply(union.crop(tuple(a['b'])),a['mask']).getbbox()
  union.paste(255,tuple(a['b']),a['mask'])
 assert union.tobytes()==expected.tobytes()
 rest=[(a,r)for a,r in roles if r['role'] not in ('heading0','heading1')]
 checks=reg.contrast(k,im,old,out,tr,rest)
 for i,(a,r)in enumerate(hh):
  other=hh[1-i][0]
  ref=im.copy()
  ref.paste((244,220,169),tuple(other['bb']),other['raw'].getchannel('A'))
  assert v.spot(im,ref,a,r['src'])
  row=c.measure(im,old,out,tr,r)
  row['composite_miss']=row['missed']
  row['missed']=c.measure(im,c.cropprint(c.print_fit(ref)),out,tr,r)['missed']
  row['split_heading']=True
  checks.append(row)
 return checks
