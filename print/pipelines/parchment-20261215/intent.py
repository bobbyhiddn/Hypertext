"""One straight column, one paired study, same scale. Measure source ink in master pixels."""
from survey import *
from itertools import pairwise
from functools import cache
from PIL import Image,ImageDraw,ImageFilter,ImageChops,ImageStat
import plate03 as reg
v=q.v;c=q.c;h=q.h
read=lambda f:json.loads(Path(f).read_text())
refs={'w003':'MIGHTY','w004':'SCATTER','w065':'PELEG','w015':'SPEAK'}
TOP=650; END=1220; RIGHT=960; LEFT=83
def init(k):
 z,g,p,w=b.DATA[k]=source.load(k); card=z['card'];im=v.master(k)
 A,B,H=q.language(k,im)
 # q.bands partitions every component including points and accents exactly once.
 for i,(side,lang,prefix) in enumerate(((A,'HEBREW','OT'),(B,'GREEK','NT'))):
  assert [t['text'] for t in side[2-i:4-i]]==[card[lang],card[lang+'_TRANSLIT']]
  ref=side[4-i:]
  assert [z['text'].removeprefix('• ')for z in ref]==(prefix+' Refs: '+card[prefix+'_REFS']).split(' • ')
  assert k!='w090' or len(ref)==4
  assert ' '.join(u['text']for u in side[:2-i]).replace(' ','')==('GREEK'if i else 'HEBREW/ARAMAIC')
 assert card==v.wordcopy(k) and len(card['TRIVIA_BULLETS'])==3
 return z,g,p,w,im,(A,B,H)
def play(k,g,words,width):
 # Prefer keeping comparisons on one line. If longer than the column, use SCATTER's
 # approved break before the number and keep the comparison together.
 ts=g[0];n=len(ts)
 def end(i):
  return i==n or words[i-1].endswith(('.','?','!'))
 def cost(i):
  if i==n:return 0
  a,t=words[i-1:i+1]
  if a in ('up','or') or t=='or' or words[i-2:i]==['up','to']:return None
  if a in ('LORE','CONTEXT','COMPLEXITY'):return 9500
  if a=='Chapter' or a+' '+t in ('one card','your hand','those chosen','the Tower.','the Chapter','card type','total LORE','total CONTEXT'):return 1200
  if a.endswith(('.', ';')):return -190
  return 400 if a in ('a','the','and','those','each','of','to','or','with','into','that','then','from','in','if','an','If','on','your') else 0
 opts={1:{0:(0,[])}}
 for i in range(1,n):
  if i not in opts:continue
  for j in range(i+1,n+1):
   if j>i+1 and end(j-1):break
   w=sum(u[1] for u in ts[i:j])
   if w+8*(j-i-1)>width:break
   if cost(j) is None:continue
   sp=min(11,(width-w)//max(1,j-i-1))
   r=b.row(ts[i:j],[sp]*(j-i-1))
   for ht,(s,L) in opts[i].items():
    gap=0 if i==1 else 20 if end(i) else 7
    z=ht+r[1]+gap
    if z>END-700:continue
    score=s+cost(j)+640+(width-r[0])**2*(.006 if end(j) else .022)+42*(11-sp)**2
    if j==i+1:score+=1000
    if z not in opts.setdefault(j,{})or score<opts[j][z][0]:opts[j][z]=(score,L+[(r,gap,i,j)])
 if not opts.get(n):return
 height,(score,L)=min(opts[n].items(),key=lambda t:t[1][0]+max(0,t[0]-475)**2*2)
 return L
def blocks(k,j,width):
 # Keep scripture references beside the original heading.
 col=b.DATA[k][1][j]
 choices=b.choices(k,j,width,'head')
 if not choices:return []
 small=choices[0][0]
 return sorted([a for a in choices if a[0]<=small+22],key=lambda a:a[0]*2+a[1])[:8]
def row2(seq,spaces):return b.row([b.center(s) for s in seq],spaces)
def notes(k,S,full,compressed):
 A,B,H=S
 answer=[]
 for i,side in enumerate([([H]+A[2:] if full else A),B]):
  nt=1 if full or i else 2
  rows=[[(f,0)] for f in side[:nt+2]]
  cites=side[nt+2:]
  while cites:
   if compressed and len(cites)==2 and abs(cites[0]['b'][1]-cites[1]['b'][1])<6:
    rows.append([(cites[0],0),(cites[1],v.width(cites[0])+9)])
    break
   rows.append([(cites[0],0)]);cites=cites[1:]
  def dim(r):return max(x+v.width(a)for a,x in r),max(v.ht(a)for a,x in r)
  dims=[dim(r)for r in rows]; ww,hh=zip(*dims)
  gaps=[]
  for j in range(1,len(rows)):
   src=min(z['b'][1]for z,x in rows[j])-max(z['b'][3]for z,x in rows[j-1])
   pt=min(c.trimbox(z['b'])[1] for z,x in rows[j])-max(c.trimbox(z['b'])[3]for z,x in rows[j-1])
   gaps.append(max(src,(pt*1536+1033)//1034,6 if j!=nt+2 else 8))
  answer.append((rows,nt,ww,hh,gaps))
 return answer
def column_need(notes,width):
 (a,m,wa,ha,ga),(d,n,wd,hd,gd)=notes
 # Align scripts and readings. The gap in the centre hairline follows the longest original word.
 header=max(sum(ha[:m])+sum(ga[:m-1])+max(ga[m-1],10),hd[0]+max(gd[0],10))
 script=max(ha[m]+max(ga[m],10),hd[1]+max(gd[1],10))
 trans=max(ha[m+1]+ga[m+1],hd[2]+gd[2])
 refs=max(sum(ha[m+2:])+sum(ga[m+2:]),sum(hd[3:])+sum(gd[3:]))
 need=max(wa[m]+wd[1]+12,max(wa[:m])+wd[0]+16,max(wa[m+1:])+max(wd[2:])+16)
 if need>width:return
 return [header,script,trans,refs]
def choose(k,g,w,S):
 variants=[]
 for full,compressed in [(0,0),(0,1),(1,0),(1,1)]:
  variants.append((full,compressed,notes(k,S,full,compressed)))
 distance=max(24,b.floor(k,'verses'))
 air=max(30,b.floor(k,'NT and notes'))
 best=None
 for axis in (497,481,465,449,433,417,401,385):
  width=RIGHT-axis-21
  if best and best[0]<(497-axis)*.95:break
  L=play(k,g,w,axis-LEFT-23)
  if not L:continue
  vv=[blocks(k,j,width)for j in [1,2]]
  for full,compact,arr in variants:
   nh=column_need(arr,width)
   if not nh:continue
   for o in vv[0]:
    for n in vv[1]:
     left=END-TOP-o[0]-n[0]-distance-air-sum(nh)
     if left<0:continue
     cost=(497-axis)*.95+32*compact+58*full+max(0,19-left)*1.8
     cost+=.16*(o[1]+n[1])+.09*abs(left-50)
     if not best or cost<best[0]:
      best=(cost,axis,L,o,n,arr,nh,distance,air,left,full,compact)
 return best
def probe(k):
 try:
  z,g,p,w,im,S=init(k); choice=choose(k,g,w,S)
  if not choice:return [k,z['card']['WORD'],'held']
  _,axis,L,o,n,arr,nh,d,a,left,f,u=choice
  return k,z['card']['WORD'],axis,len(L),o[0],n[0],d,a,sum(nh),left,f,u
 except Exception as e:
  import traceback
  return k,repr(e),traceback.format_exc()[-430:]
if __name__=='__main__':
 from collections import Counter
 with ProcessPoolExecutor(max_workers=5) as pool:r=list(pool.map(probe,[k for k in keys if k not in refs]))
 (D/'fits.json').write_text(json.dumps(r))
 print('axis',Counter(t[2]for t in r if len(t)>3),'heading and references',Counter(tuple(t[-2:])for t in r if len(t)>3))
 print('holds', [t for t in r if len(t)==3][:5])
 for t in r:
  if len(t)>3 and (t[2]<433 or t[9]<6 or t[0] in ['w006','w014','w020','w021','w023','w070','w090']):print(t)
