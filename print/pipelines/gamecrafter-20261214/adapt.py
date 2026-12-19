from pathlib import Path
import shutil
D=Path(__file__).resolve().parent
S=D.parent/'workbench-04'
def edit(name,*repls):
 s=(S/name).read_text()
 for a,b in repls:
  assert s.count(a)==1,a
  s=s.replace(a,b)
 (D/name).write_text(s)
edit('source.py',("K=['w003','w004','w020','w023']","K=[]"))
edit('lines.py',('return max(a[0]',"""if not a and tag.startswith('verse lines'):
        n,t=q.interp(k,int(tag[-1]))
        return max(n,(t*1536+1033)//1034)
    return max(a[0]"""),('if b==n and b-a==1:continue','if not j and b==n and b-a==1:continue'),('([8,7] if j','([8,7,6] if j'))
edit('plans.py',("rows=[row([center(t)],[])for t in u[:3]]+[row([center(t)for t in u[3:]],[10])]", """rows=[row([center(t)],[])for t in u[:3]]
        refs=u[3:]
        if len(refs)==3:
            cut=min((1,2),key=lambda n:max(sum(t[1] for t in group)+8*(len(group)-1) for group in [refs[:n],refs[n:]]))
            groups=[refs[:cut],refs[cut:]]
        else: groups=[refs]
        rows.extend(row([center(t)for t in part],[8]*(len(part)-1))for part in groups)"""),("gaps=[floor(k,f'note{j+1}-{a}') for a in (1,2,3)]","gaps=[max(5,floor(k,f'note{j+1}-{a}')) for a in (1,2,3)]+([max(6,floor(k,f'note{j+1}-5'))] if len(rows)==5 else [])"),("if i==1:A(644,834);h(846);P(858,1012,near='below');h(1028);L(1044,1224)","""if i==1:
        A(644,824);h(836)
        box(1,849,1016,'head',63,504)
        box(2,849,min(1016,1040-air),'head',528,969)
        v(516,847,1018);h(1028);L(1040,1224)"""))
edit('place04.py',("need=next(t[3] for t in z['spacing'] if t[:2]==[unit,tag])","""need=next((t[3] for t in z['spacing'] if t[:2]==[unit,tag]),None)
            if need is None:
                assert tag.startswith('verse lines')
                need=q.interp(k,int(tag[-1]))[0 if unit=='native' else 1]"""),('for t in range(1,5):','for t in range(1,len(G[j])):'))
edit('ink04.py')
edit('marks.py')
