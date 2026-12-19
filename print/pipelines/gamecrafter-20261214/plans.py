"""Fixed type areas and continuous rules. Coordinates in master pixels, right/bottom exclusive."""
from lines import *
X,R=64,968
names=['Parallel','Ledger','Center','Lexicon','Lines','Columns','Chronicle','Foot','Margin','Bookends']
def layout(i,k):
    areas={};rules=[]
    def box(j,y,b,mode='head',x=X,r=R):
        areas[j]=(x,y,r,b,mode)
    def h(y,left=X,right=R):rules.append((left,y,right,y))
    def v(x,y,b):rules.append((x,y,x,b))
    def A(y,b,m='lead'):box(0,y,b,m)
    def L(y,b):
        box(3,y,b,'note',X,504);box(4,y,b,'note',528,R)
        v(516,y-3,b+3)
    air=floor(k,'NT and notes')
    def P(y,b,mode='head',near=None):
        box(1,y,b,mode,X,496)
        # Inner padding reserves the source gap to the language headings, including trim rounding.
        start,stop=(max(y,824+air) if i==8 else y),b
        if near=='below':stop=min(b,1044-air)
        if near=='above':start=max(y,1032+air)
        box(2,start,stop,mode,536,R)
        v(516,y-2,b+2)
    def side(y,b,top=False):
        box(0,y,b,'lead' if top else 'head',X,526)
        box(1,y,y+156,'ref' if top else 'head',552,R)
        box(2,y+194,b if top else min(1044-air,b),'ref' if top else 'head',552,R)
        v(539,y,b);h(y+175,539,R)
    def S(y,b):
        box(1,y,y+min(78,b-y-78-floor(k,'verses')),'inline')
        box(2,b-78,b,'inline')
        h((y+b)//2)
    if i==1:
        # Full-width play, parallel readings, parallel original-language notes.
        # These rules stay put for every Word. Adjust inner padding only.
        A(644,821);h(826)
        box(1,832,1022,'head',63,504)
        box(2,832,1022,'head',516,969)
        v(510,832,1022);h(1028);L(1034,1225)
    if i==2:side(644,1014);h(1029);L(1044,1224)
    if i==3:P(643,796);h(808);A(820,1031,'head');h(1038);L(1045,1225)
    if i==4:A(644,832);h(842);L(852,1032);h(1050);P(1068,1224,'ref','above')
    if i==5:L(643,823);h(831);A(839,1017);h(1029);S(1041,1225)
    if i==6:P(643,796,'ref');h(808);A(820,1028,'split');v(516,821,1027);h(1036);L(1044,1224)
    if i==7:S(643,827);h(839);A(851,1029);h(1037);L(1045,1225)
    if i==8:L(644,824);h(841);P(859,1016);h(1028);A(1040,1225)
    if i==9:L(644,824);h(837);side(850,1224,True)
    if i==10:box(1,644,722,'inline');h(731);L(740,920);h(929);A(938,1122);h(1134);box(2,1146,1224,'inline')
    assert sorted(areas)==list(range(5))
    return areas,rules

def options(k,j,box):
    x,y,r,b,mode=box;W=r-x;H=b-y
    if mode=='note':
        u=DATA[k][1][j]
        rows=[row([center(t)],[])for t in u[:3]]
        refs=u[3:]
        if len(refs)==3:
            cut=min((1,2),key=lambda n:max(sum(t[1] for t in group)+8*(len(group)-1) for group in [refs[:n],refs[n:]]))
            groups=[refs[:cut],refs[cut:]]
        else: groups=[refs]
        rows.extend(row([center(t)for t in part],[8]*(len(part)-1))for part in groups)
        gaps=[max(5,floor(k,f'note{j+1}-{a}')) for a in (1,2,3)]+([max(6,floor(k,f'note{j+1}-5'))] if len(rows)==5 else [])
        assert max(t[0]for t in rows)<=W
        return [(sum(gaps)+sum(t[1]for t in rows),0,rows,gaps,10)]
    if mode=='split':
        out=[]
        for _,cost,rows,gg,sp in choices(k,j,438,'lead'):
            for t in range(2,len(rows)-1):
                left,right=rows[:t],rows[t:]
                ht=lambda s:sum(r[1]for r in s)+8*(len(s)-1)
                last=DATA[k][-1][left[-1][3][-1][0]]
                score=cost+abs(ht(left)-ht(right))*.10-(9 if last.endswith(('.',';',','))else 0)
                out.append((max(ht(left),ht(right)),score,(left,right),None,sp))
        return sorted(out,key=lambda e:e[0])
    return choices(k,j,W,mode)
def test():
 for i in range(1,11):
    print(i,names[i-1])
    for k in K:
        areas,rules=layout(i,k)
        need=[];bad=[]
        for j,box in sorted(areas.items()):
            x,y,r,b,m=box;ops=options(k,j,box)
            gap=(b-y-ops[0][0]) if ops else -1000
            if gap<0:bad.append((j,gap))
            need.append(gap)
        print(k,need, bad or '')
if __name__=='__main__':test()
