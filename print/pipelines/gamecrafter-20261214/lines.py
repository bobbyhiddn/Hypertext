"""All offsets integer at 1024 x 1536. Break only at real gaps in source ink."""
from functools import cache
from itertools import pairwise
from source import K,load,q
DATA={k:load(k) for k in K}
def floor(k,tag):
    a=[m for _,t,_,m in DATA[k][0]['spacing'] if tag==t]
    if not a and tag.startswith('verse lines'):
        n,t=q.interp(k,int(tag[-1]))
        return max(n,(t*1536+1033)//1034)
    return max(a[0],(a[1]*1536+1033)//1034) # protect either rounding
def roles(k,j):
    z,g,p,w=DATA[k]
    if not j: return w
    return ['title','ref']+['verse']*(len(g[j])-2)
@cache
def cuts(k):
    hd,ts,_=q.atoms(k)
    w=DATA[k][-1]
    assert [t['token'] for t in ts]==w[1:]
    return {i for i in range(1,len(w)-1) if not q.allowed(ts,i) or w[i]=='Chapter'}
def row(units,sp):
    assert len(sp)==len(units)-1
    up=max(f[3] for f in units)
    down=max(f[2]-f[3] for f in units)
    x=0; xy=[]
    for (n,w,h,b),gap in zip(units,[*sp,0]):
        xy.append((n,x,up-b));x+=w+gap
    return x,up+down,up,xy
def center(u):
    n,w,h,_=u
    return n,w,h,h
def label(k,j,flip=False):
    us=DATA[k][1][j]
    if j==0:return row([center(us[0])],[])
    return row([center(t)for t in (us[1::-1] if flip else us[:2])],[max(20,floor(k,['','OT title','NT title'][j])+2)])
def gap(k,j,i,space):
    if j:return space
    w=DATA[k][-1][i]
    return 24 if w.endswith('.') else 16 if w.endswith(';') else space
def breaks(k,j,i,n,ws):
    if not j:return i not in cuts(k)
    return not (i<n and ws[i][2]<9)
def penalty(k,j,i,last,left):
    if j:return (9 if last and left==1 else 0)
    if left==1:return 35
    if last:return 0
    w=DATA[k][-1];t=w[i]
    if t.endswith(('.',';')):return -4
    if t+' '+w[i+1] in ('your hand.','chosen cards','one card','card type','those chosen','the Tower.','another player','the Chapter','total LORE','total CONTEXT'):return 7
    return 4 if t in ('of','a','an','the','and','to','that','from','your','If','if','puts','whose','one','those','another','then','Then','in','into','chosen','has') else 0
def join(a,b,space):
    w,h,base,pts=a
    k,l,t,Q=b;top=max(t,base)
    return (w+k+space,top+max(h-base,l-t),top,[(n,x,y+top-base)for n,x,y in pts]+[(n,x+w+space,y+top-t)for n,x,y in Q])
@cache
def wrap(k,j,W,mode,space):
    """Store a Pareto frontier over exact ink heights, break cost and line count."""
    us=DATA[k][1][j];start=2 if j else 1; n=len(us); head=label(k,j,mode=='ref')
    if head[0]>W:return ()
    fromleft=mode in ('lead','inline')
    # A dedicated header sits outside this paragraph. Inline headings get their own gap.
    states={start:{(0,0):(0,())}}
    for a in range(start,n):
        if a not in states:continue
        for b in range(a+1,n+1):
            if not breaks(k,j,b-1,n-1,us):continue
            if not j and b==n and b-a==1:continue
            line=row(us[a:b],[gap(k,j,i,space) for i in range(a,b-1)])
            if fromleft and a==start:
                line=join(head,line,12 if j else 24)
            width,h,_,_=line
            if width>W:break
            if j and fromleft and a>start and width>W-us[0][1]-24:break
            score=penalty(k,j,b-1,b==n,b-a)
            score+=26*((W-width)/W)**2
            if not j and a>start and DATA[k][-1][a-1].endswith('.'):score-=2
            cost=score+12
            m=states.setdefault(b,{})
            for (r,ht),(s,prev) in states[a].items():
                key=(r+1,ht+h)
                if key not in m or m[key][0]>s+cost:m[key]=(s+cost,prev+(line,))
    return tuple(states.get(n,{}).values())
def linegaps(k,j,mode,rows):
    title=floor(k,['','OT title','NT title'][j]) if j else 15
    inter=floor(k,'verse lines '+str(2*j-1)) if j else 8
    if j: assert inter>=q.interp(k,2*j-1)[0]
    return [(title if i==1 and mode not in ('lead','inline') else max(inter,6))for i in range(1,len(rows))]
@cache
def choices(k,j,W,mode):
    opts=[]
    for space in ([8,7,6] if j else [12,11,10]):
        for s,rows in wrap(k,j,W,mode,space):
            if mode not in ('lead','inline'):rows=(label(k,j,mode=='ref'),)+rows
            gaps=linegaps(k,j,mode,rows)
            h=sum(u[1] for u in rows)+sum(gaps)
            opts.append((h,s+((8 if j else 12)-space)**2*3,rows,gaps,space))
    return sorted(opts,key=lambda a:a[:2])
def examine():
    for j in (0,1,2):
        for W in ([902,710,518,498,472,448,438,426,410,400] if j==0 else [902,700,486,460,436,428,414,400,384]):
            for mode in ('head','lead'):
                print(j,W,mode,*[next(((h,len(r))for h,s,r,_,_ in choices(k,j,W,mode)),'--')for k in K])
if __name__=='__main__':examine()
