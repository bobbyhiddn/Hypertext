from pathlib import Path
old=Path('/home/cap/deliveries/hypertext/poker-folios-20261219')
s=(old/'design.py').read_text().replace('Poker folios','Tarot folios')
s=s[:s.index('for key,n in')]+"""for key in ['Face','Back']:
 p=D/'ref'/('tarotfolio-'+key.lower()+'.png')
 a=Image.open(p).convert('RGBA')
 assert a.size==(3375,1500)
 for x in (862,1687,2512):
  assert all(a.getpixel((x,i))==(102,166,95,255) for i in (270,810,1140))
 guides[key]=digest(p)
"""+s[s.index('files={'):]
s=s.replace('3075,1125','3375,1500').replace('21,8','22,10').replace('64,23','64,29').replace('234,85','234,104').replace('670,245','670,298')
s=s[:s.index('def cover(')]+"""def cover(i,name,sub):
 import sys
 sys.path.insert(0,str(R/'stout-20261219'))
 import stamp as st
 x=start;c=x+412
 bg=st.cloth(863,1500,i==1,seed=401+i)
 st.dust(bg,188,3+i)
 im.paste(bg,(0,0))
 center=bg.crop((38,38,863,1463))
 st.frame(center,48)
 st.label(center,(412,180),'BABEL   /   ALPHA',34,'s',st.pale,7,540)
 st.label(center,(412,319),'Hypertext',145,'b',foil=True,lim=668)
 st.rule(st.ImageDraw.Draw(center),412,450,216,19)
 st.portal(center,480,323,539,i,135)
 st.label(center,(412,1000),name,80,'b',lim=638)
 st.label(center,(412,1100),sub,48,'i',lim=660)
 st.rule(st.ImageDraw.Draw(center),412,1195,160,15)
 st.label(center,(412,1275),('I' if i==2 else 'II')+'    /    OPEN FLAT',32,'s',st.pale,6,515)
 im.paste(center,(x,38))
 for txt,z,size,box in st.records[-5:]:
  assert size==center.size
  rec.append(dict(panel=tag,txt=txt,px=z,box=box))
 artlog['stamp'+str(i)]=dict(file=str(S/f'printA/native/w{i:03}.png'),sha256=digest(S/f'printA/native/w{i:03}.png'))
"""+s[s.index('def wrap('):]
s=s[:s.index('def grid(')]+"""gstep=dict(lot=69,cost=67,match=62)
def grid(x,y,kind):
 header,*data=grids[kind];step=gstep[kind]
 xc=[x+17,x+448,x+636] if kind!='match' else [x+97,x+686]
 for j,row in enumerate([header]+data):
  shade=tint if j==0 else ('#f1dfbb' if j%2 else '#fff9ec')
  t=y+j*step
  draw.rectangle((x,t,x+704,t+step-1),fill=shade)
  if kind=='match' and j:im.paste(art(-2,51,51,cuts[j-1]),(x+17,t+5))
  for m,(xx,s) in enumerate(zip(xc,row)):
   put(xx,t+(14 if j==0 else 12),s,36 if j==0 else 41 if kind=='match' else 43,'a' if j==0 else 'b' if m else 'r',white if j==0 else tint,'l' if m==0 else 'r' if len(xc)==2 else 'c')
 return step*(len(data)+1)
"""
Path('design.py').write_text(s)
s=(old/'make.py').read_text()
for a,b in [('dict(match=52,cost=53,lot=54)','gstep'),('624','682'),('642','703'),('644','705'),('643','704'),('322','352'),('start+53;y=99','start+60;y=107'),(',30,',',34,'),(',145',',157'),('x,168,title,63','x,184,title,72'),('range(46,32,-1)','range(50,35,-1)'),('1.165','1.18'),('1028-251','1394-288'),('>=13*','>=16*'),('gap=min(32','gap=min(41'),('or z<37','or z<40'),(' y=251',' y=288'),('1538,4*563','1687,4*750'),('1538,563','1687,750'),('*577','*764'),('750*j','825*j'),('t+750,1088','t+825,1463'),('750-r','825-r'),('1050-b','1425-b'),(')<39',')<46')]:s=s.replace(a,b)
s=s.replace('y=288\n for kind,h,v in items:', '''y=288
 for idx,(kind,h,v) in enumerate(items):''').replace('  y+=h+gap','''  y+=h+gap
  if idx<len(items)-1 and items[idx+1][0]=='heading':y+=5
  elif kind=='heading':y-=6''')
s=s.replace('info.append([tag,title,z,step,gap,y-gap])','''assert y-gap<=1402,(tag,y-gap)
 if y-gap<=1315:
  import stamp as st
  st.rule(draw,x+352,(y-gap+1408)//2,121,13)
 info.append([tag,title,z,step,gap,y-gap])''')
Path('make.py').write_text(s)

