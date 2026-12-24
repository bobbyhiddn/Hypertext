from pathlib import Path
p=Path('ink04.py')
s=p.read_text()
a="        assert ' '.join(fs[3:])==lang+' Refs: '+z['card'][lang+'_REFS']"
b="""        # FLOOD's source uses a line break between the second and third references.
        if k=='w090':
            assert len(fs)==6 and mappable_rows(k,j)==[[0,1],[2]]
            assert fs[3]+' '+fs[4]+' • '+fs[5]==lang+' Refs: '+z['card'][lang+'_REFS']
            assert len(z['card'][lang+'_REFS'].split(' • '))==4
        else:
            assert ' '.join(fs[3:])==lang+' Refs: '+z['card'][lang+'_REFS']"""
assert s.count(a)==1
s=s.replace(a,b).replace("def source(k):","""def mappable_rows(k,j):
    ids=[t[0] for t in DATA[k][1][j][3:]]
    return [[ids.index(i) for i in row] for row in make(1,k)['lines'][j][3:]]
def source(k):""")
p.write_text(s)
p=Path('place04.py')
s=p.read_text()
a='    coords=[pos[n] for n in range(len(p))]'
b="""    if k=='w021':
        # Register all of BROTHER's final OT line one pixel lower, no inter-dot shifts.
        assert lines[1][-1]==list(range(47,55))
        assert [pos[n] for n in (48,49,50)]==[[164,1007],[177,1007],[190,1007]]
        for n in lines[1][-1]:pos[n][1]+=1
    coords=[pos[n] for n in range(len(p))]"""
assert s.count(a)==1
p.write_text(s.replace(a,b))
t=Path('test.py').read_text()
t=t.replace("   frame.save(d/", """   assert all(areas[0]<=m['boxes'][n][0] and areas[1]<=m['boxes'][n][1] and areas[2]>=m['boxes'][n][2] and areas[3]>=m['boxes'][n][3] for j,areas in m['regions'].items() for line in m['lines'][j] for n in line)
   ctl=b.Image.new('RGB',frame.size,frame.getpixel((0,0)))
   ctl.paste(out.resize((689,1034),b.Image.Resampling.LANCZOS),(68,45))
   assert ctl==frame
   (d/'native').mkdir(exist_ok=True)
   out.save(d/'native'/(k+'.png'),compress_level=2)
   frame.save(d/""")
Path('rebuild.py').write_text(t+"\n assert not bad,bad[:2]\n")
