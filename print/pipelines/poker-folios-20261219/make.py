from panels import A,B,grids
from pathlib import Path
exec((Path(__file__).resolve().parent/'design.py').read_text())
cuts=[v['crop'] for v in json.loads((R/'illustrated/fold-03/first/cuts.json').read_text()) if v['card']=='l002']
assert len(cuts)==5
rec=[]; info=[];problem=[]
def layout(blocks,z,s):
 packed=[]
 for b in blocks:
  if b[0]=='@':
   k,h=map(int,b[1:].split(','));packed.append(('image',h,k))
  elif b[0]=='=':
   n=b[1:]; packed.append(('grid',len(grids[n])*dict(match=52,cost=53,lot=54)[n],n))
  elif b[0]=='!':
   sz=40
   while face(sz,'b').getlength(b[1:])>624:sz-=1
   packed.append(('note',sz+25,(b[1:],sz)))
  elif b[0]=='+':
   sz=z+1
   while face(sz,'b').getlength(b[1:])>642:sz-=1
   packed.append(('heading',sz+2,(b[1:],sz)))
  else:
   ls=wrap(b,face(z),642)
   packed.append(('body',s*(len(ls)-1)+z,ls))
 return packed
def panel(i,section,title,blocks):
 x=start+53;y=99
 put(x,y,section,30,'a',brass,'l',3)
 put(x+644,y,('I' if sheet==0 else 'II')+'  /  %02d'%i,30,'b',tint,'r')
 line(x,145,x+644,145,sand,2);jewel(x+322,145,7,brass)
 put(x,168,title,63,'b',tint)
 for z in range(46,32,-1):
  step=round(z*1.165)
  items=layout(blocks,z,step)
  extra=1028-251-sum(q[1] for q in items)
  if extra>=13*(len(items)-1):break
 gap=min(32,extra//(len(items)-1))
 if gap<10 or z<37: problem.append((tag,'tight',z,gap))
 y=251
 for kind,h,v in items:
  if kind=='image':band(x,y,644,h,v)
  if kind=='grid':assert grid(x,y,v)==h
  if kind=='note':
   draw.rectangle((x,y,x+643,y+h-1),fill=tint)
   put(x+322,y+12,*v,'b',white,'c')
  if kind=='heading':put(x,y,*v,'b',brass)
  if kind=='body':
   for j,row in enumerate(v):put(x,y+j*step,row,z)
  y+=h+gap
 info.append([tag,title,z,step,gap,y-gap])
def save(img,path):img.save(path,dpi=(300,300),compress_level=7)
ground=texture()
filesout=[]
proof=Image.new('RGB',(1538,4*563+3*14),navy)
for sheet,(label,rows,tint) in enumerate([('Learn',A,navy),('Table',B,teal)]):
 for side in range(2):
  im=ground.copy(); draw=ImageDraw.Draw(im)
  for j in range(4):
   start=38+750*j;i=4*side+j+1;tag=label+'-%02d'%i
   if i==1:cover(*rows[0])
   else:panel(i,*rows[i-1])
  suffix=('Face','Back')[side];name=f'{sheet+1}-{label}-{suffix}.png'
  save(im,D/'checks'/name)
  upload=im.transpose(Image.Transpose.ROTATE_180) if side else im
  save(upload,D/'Upload'/name)
  filesout.append(name)
  proof.paste(im.resize((1538,563),Image.Resampling.LANCZOS),(0,(2*sheet+side)*577))
  for j in range(4):
   t=38+750*j
   img=im.crop((t,38,t+750,1088))
   img.save(D/'checks'/(label+'-%02d.jpg'%(4*side+j+1)),quality=95)
for q in rec:
 l,t,r,b=q['box']
 if min(l,750-r,t,1050-b)<39:problem.append(q)
for tag in sorted(set(q['panel'] for q in rec)):
 g=[v for v in rec if v['panel']==tag]
 for i,v in enumerate(g):
  l,t,r,b=v['box']
  for a in g[i+1:]:
   L,T,U,Bb=a['box']
   if min(r,U)>max(l,L) and min(b,Bb)>max(t,T):problem.append((tag,v['txt'],a['txt']))
proof.save(D/'checks/overview.jpg',quality=94,subsampling=0)
(D/'checks/layout.json').write_text(json.dumps(dict(guides=guides,files=filesout,text=rec,sizes=info,art=artlog,errors=problem),indent=1,ensure_ascii=False))
print(*info,sep='\n');print(len(rec),'lines;',len(problem),'flags',problem[:15])
if problem:raise SystemExit(1)

