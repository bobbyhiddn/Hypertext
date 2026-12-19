from audit import *
def revised(k,im,z,pts,data,n):
 # Where possible, let the two separate language fields give up equal amounts of
 # empty paper independently. Do not move anything into the center divider.
 if k=='w052':return dict(reason='touching dot',old=z['old'],junctions=[[250,694,270,720]])
 if z['reason']!='height':return z
 choices=slack(k,im)
 base=[c for c in choices if c[0]!='languages']
 # Allow one further row from each of the two verse margins. Minimum five in either.
 for choice in base:
  if choice[0] in ('OT','NT') and choice[1]<960:choice[3]+=1
 cols=[[(92,492)],[(545,942)]]
 pairs=[]
 for col in cols:
  x,X=col[0]
  gaps=[['languages',1078+a,1078+b,b-a-6,col] for a,b in spans([not g for g in dark(im.crop((x,1078,X,1236)),141).getprojection()[1]]) if b-a>6]
  pairs.append(gaps)
 budget=sum(c[3] for c in base)+min(sum(c[3] for c in g) for g in pairs)
 # For the small misses, test the best balanced existing cut first. The 5-column
 # alternative is allowed only after checking its exact wraps against the words.
 best=None
 for gap in (6,5):
  d=json.loads(json.dumps(data))
  if gap<6:
   for r,q in zip(d['rows'],pts):
    col={x for x,y in q};l,t,u,b=r['box']
    r['gaps']=[(i+l,j+l) for i,j in spans([x not in col for x in range(l,u)]) if j-i>=gap]
  # Derive a fresh candidate under the measured two-column budget.
  sizes=[sum(t[3] for t in group) for group in pairs]
  extra=min(sizes)
  policy=base+([['both',1090,1090+extra,extra,[]]] if extra else [])
  trial=fit(k,im,d,pts,n,policy=policy,min_gap=gap)
  if trial['reason']=='geometry':
   used=sum(b-a for tag,a,b,_ in trial['cuts'] if tag=='both')
   trial['cuts']=[v for v in trial['cuts'] if v[0]!='both']
   for col in pairs:trial['cuts']+=reclaim(col,used)
   trial['split_language']=used;trial['gap']=gap
   return trial
  if not best or trial['short']<best['short']:best=trial
 return best
if __name__=='__main__':
 cur=json.load(open('word-plan.json'))
 proofs=Image.new('RGB',(1680,1920),'#dedede')
 cols=[0,0]
 for k,both in cur.items():
  if not any(z['reason']!='geometry' for z in both.values()) and k!='w052':continue
  im=get(k,True);d,pts,units=read_lines(k,im)
  for i,n in enumerate(('15','20')):
   z=revised(k,im,both[n],pts,d,int(n));both[n]=z
   if z['reason']=='geometry' and 'gap' in z:
    print(k,n,'new',z['gap'],z['split_language'])
    mask=test(k,im,z,d,pts,n);m=band(k,im,z,mask,n)
    proofs.paste(m.resize((800,round(800*m.height/914))),(i*840+32,cols[i]*200+10));cols[i]+=1
   if z['reason']=='height':print(k,n,'short',z['short'])
 print(Counter((n,q['reason']) for v in cur.values() for n,q in v.items()))
 (D/'revised.json').write_text(json.dumps(cur,indent=1))
 proofs.crop((0,0,1680,200*max(1,max(cols)))).save('additional.png')

