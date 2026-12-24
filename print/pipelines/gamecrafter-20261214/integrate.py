from pathlib import Path
p=Path('place04.py')
s=p.read_text()
assert s.count('def make(i,k):')==1
s=s.replace('def make(i,k):','''from spacing import inset
def make(i,k):
    m=register(i,k,False)
    if any(v[1]=='verses' for v in check(m)[1]):
        m=register(i,k,True)
    return m
def register(i,k,wide):''')
s=s.replace("areas,rules=layout(i,k)","frame,rules=layout(i,k)\n    areas=inset(k,frame,wide)")
s=s.replace("regions=areas,rules=rules","regions=frame,insets=areas,rules=rules")
p.write_text(s)
