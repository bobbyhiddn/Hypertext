from render import *
def proof_air(k,meta,fields):
 issues=[];report=[]
 for unit,fn in [('native',list),('paper',c.trimbox)]:
  run={j:[fn(f['dst']) for f in fields if f['group']==j] for j in range(6)}
  def gap(a,b):return min(v.gaps(x,y) for x in a for y in b)
  def record(tag,a,b):
   report.append((unit,tag,a,b))
   if a<b:issues.append((k,unit,tag,a,b))
  title,oldOT,tn,oldNT=[fn(a['b']) for a in v.labels(k)]
  record('OT title',gap(run[0],run[1]),oldOT[1]-title[3])
  record('NT title',gap(run[2],run[3]),oldNT[1]-tn[3])
  record('verses',gap(run[0]+run[1],run[2]+run[3]),tn[1]-oldOT[3])
  ab=[fn(b) for b in meta['marks']]
  record('ability',gap(ab,run[0]+run[1]+run[2]+run[3]),title[1]-fn(v.data['entries'][k]['observation']['body']['box'])[3])
  y=min(fn(z['src'])[1] for z in fields if z['group']>=4)
  record('NT and notes',gap(run[2]+run[3],run[4]+run[5]),y-oldNT[3])
  for j in [4,5]:
   src=[fn(z['src']) for z in fields if z['group']==j];dst=run[j]
   amt=sum(z['role'].startswith('heading') for z in fields if z['group']==j)
   for i in range(amt,len(src)):
    prev=src[:amt] if i==amt else [src[i-1]]
    need=max(0,src[i][1]-max(q[3] for q in prev))
    record('note'+str(j)+'-'+str(i),dst[i][1]-dst[i-1][3],need)
  record('paired',gap(run[4],run[5]),10 if unit=='native' else 6)
  for line in meta['lines']:
   n=line['verse'];f=v.labels(k)[n]
   need=2 if unit=='paper' else 4
   if v.ht(f)>48:
    mid=f['b'][1]+v.ht(f)/2
    up,down=[fn(v.getbb([a for a in f['components'] if ((a[1]+a[3])/2<mid)==flag])) for flag in (True,False)]
    need=max(need,down[1]-up[3])
   ls=list(map(fn,line['rows'][line['intro']:]))
   if len(ls)>1:record('verse lines '+str(n),min(b[1]-a[3] for a,b in pairwise(ls)),need)
 return issues,report
def verify_air(k):
 try:
  im,bg,layout,rec,runs,meta=position(k)
  return proof_air(k,meta,[f for a,f in runs])[0]
 except Exception as e:return [(k,repr(e)[:120])]
if __name__=='__main__':
 with ProcessPoolExecutor(max_workers=4) as pool:b=sum(pool.map(verify_air,sys.argv[1:] or order()),[])
 print('issues',len(b),b[:28])
