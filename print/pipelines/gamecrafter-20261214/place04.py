"""Register the five blocks, retaining the original baseline offset for every word."""
from plans import *
def paragraph(k,j,box,rows,gaps,extra=0):
    x,y,r,b,mode=box
    if gaps is None:gaps=[8]*(len(rows)-1)
    spaces=list(gaps)
    spare=b-y-sum(t[1] for t in rows)-sum(gaps)
    assert spare>=0
    budget=min(round(spare*.78),sum(8 if j else 14 for _ in spaces))
    for _ in range(budget):
        # Level out successive baselines within the body. Leave extra at a new sentence.
        def desire(i):
            u,v=rows[i:i+2]
            bonus=0
            if j==0 and DATA[k][-1][u[3][-1][0]].endswith('.'):bonus=5
            if mode=='head' and i==0:bonus=4
            if j>=3:return (spaces[i]-gaps[i],i)
            return (u[1]-u[2]+spaces[i]+v[2]-bonus,i)
        n=min(range(len(spaces)),key=desire)
        spaces[n]+=1
    y+=(spare-budget)//2
    blocks=[]
    for i,((w,h,up,tiles),gap) in enumerate(zip(rows,spaces+[0])):
        header=(i==0 and mode in ('head','ref'))
        xx=x
        if j>=3 or header or (j and mode!='inline' and mode!='ref'):
            xx+=(r-x-w)//2
        elif j and mode=='inline' and i>0:
            xx+=DATA[k][1][j][0][1]+24
        elif not j and mode=='head' and r-x>700:
            xx+=(r-x-max(t[0] for t in rows[1:]))//2
        assert x<=xx<=r-w and y+h<=b,(k,j,box,i,w)
        blocks.append([(n,xx+u,y+v)for n,u,v in tiles])
        y+=h+gap
    return blocks
def fit(k,j,box):
    x,y,r,b,m=box
    def cost(o):
        h,s,rows,gaps,sp=o
        return s+max(0,(6 if j else 12)-(b-y-h))*.32
    entries=[o for o in options(k,j,box)if o[0]<=b-y]
    assert entries,(k,j,box)
    height,s,rows,gaps,sp=min(entries,key=cost)
    if m=='split':
        out=[]
        for u,t in zip((x,530),rows):
            out+=paragraph(k,j,(u,y,u+438,b,m),t,None)
        return out
    return paragraph(k,j,box,rows,gaps)
from spacing import inset
def make(i,k):
    m=register(i,k,False)
    if any(v[1]=='verses' for v in check(m)[1]):
        m=register(i,k,True)
    return m
def register(i,k,wide):
    z,g,p,w=DATA[k]
    frame,rules=layout(i,k)
    areas=inset(k,frame,wide)
    pos={};lines=[]
    for j,box in sorted(areas.items()):
        ls=fit(k,j,box);lines.append([[n for n,x,y in l]for l in ls])
        for l in ls:
            for n,x,y in l:
                assert n not in pos
                pos[n]=[x,y]
    if k=='w021':
        # Register all of BROTHER's final OT line one pixel lower, no inter-dot shifts.
        assert lines[1][-1]==list(range(47,55))
        assert [pos[n] for n in (48,49,50)]==[[164,1007],[177,1007],[190,1007]]
        for n in lines[1][-1]:pos[n][1]+=1
    coords=[pos[n] for n in range(len(p))]
    assert len(coords)==len(pos)==len(p)
    boxes=[(x,y,x+r,y+b)for (x,y),(_,_,r,b)in zip(coords,p)]
    return dict(tab=i,word=k,regions=frame,insets=areas,rules=rules,coords=coords,boxes=boxes,lines=lines)
def check(m):
    z,g,p,w=DATA[m['word']]
    k=m['word'];errs=[];report=[]
    for j,L in enumerate(m['lines']):
        ids=[n for line in L for n in line]
        exp=[t[0]for t in g[j]]
        if m['regions'][j][-1]=='ref':exp[:2]=exp[1::-1]
        assert ids==exp
        if not j:
            for line in L[:-1]:assert line[-1] not in cuts(k)
    for unit,fn in [('native',list),('paper',q.c.trimbox)]:
        B=[fn(r) for r in m['boxes']]
        rules=[fn([x-1,y-1,r+2,b+2])for x,y,r,b in m['rules']]
        def record(tag,actual,need):
            report.append([unit,tag,actual,need])
            if actual<need:errs.append(report[-1])
        def sep(U,V):return min(q.v.gaps(a,b)for a in U for b in V)
        def test(tag,U,V):
            need=next((t[3] for t in z['spacing'] if t[:2]==[unit,tag]),None)
            if need is None:
                assert tag.startswith('verse lines')
                need=q.interp(k,int(tag[-1]))[0 if unit=='native' else 1]
            record(tag,sep(U,V),need)
        record('ink',min(q.v.gaps(a,b) for n,a in enumerate(B) for b in B[:n]),4 if unit=='native' else 2)
        record('rules',sep(B,rules),4 if unit=='native' else 2)
        G=[[B[t[0]] for t in a]for a in g]
        a,o,n,l,r=G
        test('verses',o,n);test('ability',a,o+n);test('NT and notes',n,l+r);test('paired',l,r)
        for j,title in [(1,'OT'),(2,'NT')]:
            V=G[j]
            test(title+' title',V[:1],V[1:])
            rows=[[B[t] for t in line if t>=g[j][2][0]] for line in m['lines'][j]]
            rows=[t for t in rows if t]
            for u,v in pairwise(rows):test('verse lines '+str(2*j-1),u,v)
        for j in (3,4):
            for t in range(1,len(G[j])):test(f'note{j+1}-{t}',[G[j][t-1]],[G[j][t]])
        for ln in m['lines'][0]:
            for u,v in pairwise(ln):
                record('space',B[v][0]-B[u][2],10 if unit=='native' else 6)
    return report,errs
if __name__=='__main__':
    for i in range(1,11):
        for k in K:
            try:
                m=make(i,k);report,err=check(m)
                if err:print(i,k,err)
                if i in (1,2,6):print(i,k,[' '.join(DATA[k][-1][n]for n in line)for line in m['lines'][0]])
            except Exception as e:print(i,k,type(e),e)
