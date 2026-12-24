def surround(p):
 c.saveState();c.translate(0,612)
 c.bookmarkPage(str(p));c.addOutlineEntry(('Learn the game','Try a turn','At the table','Close calls and reset')[p],str(p))
 put(54,33,'H Y P E R T E X T    /    '+('I   FRONT','I   BACK','II   FRONT','II   BACK')[p]+'     •     READING PROOF 03','A',9,tint,limit=335)
 put(738,33,'US Letter landscape    /    100%    /    Duplex, flip on short edge','A',9,ink,'r',330)
 for x in (54,738):
  for y in (63,549):
   q=1 if x==738 else -1;r=1 if y==549 else -1
   rule(x+3*q,y,x+13*q,y,gold);rule(x,y+3*r,x,y+13*r,gold)
 for y in (63,549):
  for x in [225,396,567]:rule(x,y-3,x,y+3,gold,.7)
 for x in (54,738):rule(x-4,306,x+4,306,gold,.7)
 put(54,570,'Trim each sheet from the front to 9½ × 6¾ in. With the cover up, fold the lower row behind the top one.','A',9,ink,limit=513)
 put(54,584,'Pleat from left to right at the ticks. Fold behind, forward, then behind. Panels 01 and 04 face out.','A',9,ink,limit=524)
 rule(594,577,738,577,tint,1)
 for x in (594,666,738):rule(x,573,x,581,tint,.9)
 put(666,568,'2 inches at actual size','A',8.8,ink,'c')
 put(666,593,'Folded    2 3/8 × 3 3/8 in','A',8.8,ink,'c')
 c.restoreState()
def wrap(s):
 # Prefer balanced lines when they cost no extra line.
 words=s.split()
 dp={len(words):(0,[])}
 for i in range(len(words)-1,-1,-1):
  opts=[]
  for j in range(i+1,len(words)+1):
   z=' '.join(words[i:j]);w=width(z,'R',11.5)
   if w>149.02:break
   score,rest=dp[j];space=149-w
   bad=space**2 if rest else space**2*.20+max(0,46-w)**2*5
   opts.append((score+90000+bad,[z]+rest))
  dp[i]=min(opts)
 return dp[0][1]
def panel(p,j,a):
 global key,lines,images
 c.saveState();c.translate(54+(j%4)*171,549-(j//4)*243)
 head,*body=a
 num='%02d'%(8*(p%2)+j+1)
 key=('I' if p<2 else 'II')+'-'+num
 lines=[];images=[];y=232
 if p%2==0 and j==0:cover(body[0],head,body[1])
 else:
  rect(4,4,163,235,ivory)
  if num=='04':
   rect(4,4,163,24,tint);frame(4,4,163,235,tint,.72)
  section=('I    /    LEARN','I    /    TRY IT','II    /    PLAY','II    /    LOOK UP')[p]
  put(11,20,section,'A',8.8,ivory if num=='04' else tint)
  put(160,20,num,'B',11,gilt if num=='04' else gold,'r')
  if num!='04':
   rule(11,26,78,26);rule(93,26,160,26);gem(85.5,26,1.7)
  put(11,46,head,'B',16,tint)
  y=54
  for s in body:
   if s=='@map':y=table(y)
   elif s=='@match':y=match(y)
   elif isinstance(s,int):
    art(s,11,y,149,41);frame(11,y,149,41,gold,.6);y+=47
   elif s.startswith('='):
    rect(11,y,149,19,tint);put(85.5,y+13.2,s[1:],'B',11.5,ivory,'c',145);y+=24
   elif s.startswith('+'):
    put(11,y+9.7,s[1:],'B',11.5,tint);y+=15.2
   elif s.startswith('/'):
    cols=s[1:].split('|')
    if len(cols)==2:
     l,r=cols
     put(11,y+10,l,'R',11.5,ink)
     put(160,y+10,r,'B',11.5,tint,'r',149-width(l,'R',11.5)-4)
    else:
     assert len(cols)==3
     f='B' if cols[0].startswith('*') else 'R'
     rect(11,y,149,15,tint if f=='B' else tea)
     for val,x,m,mx in zip(cols,[14,98,141],['l','c','c'],[62,38,37]):
      put(x,y+11.1,val.strip('*'),f,11,ivory if f=='B' else ink,m,mx)
    y+=16.2
   else:
    for line in wrap(s):
     put(11,y+9.35,line);y+=13.55
    y+=4
  over.append((key,head,round(y-236,1)))
  if y>236.02:errors.append(('tall',key,head,round(y-236,1)))
 layout[key]=dict(side=p+1,position=j+1,title=head,text=lines,images=images,end=y)
 c.restoreState()
 key=None
def draw(pages):
 global tint
 assert len(pages)==4
 for p,side in enumerate(pages):
  tint=navy if p<2 else green
  assert len(side)==8
  surround(p)
  for j,a in enumerate(side):panel(p,j,a)
  c.showPage()
 c.save()
 (D/'draft.json').write_text(json.dumps(layout,indent=1,ensure_ascii=False))
 print('Vertical slack in points',[(n,-v) for n,_,v in over])
 if errors:
  for e in errors:print(*e)
  raise SystemExit(1)
 (D/'candidate.pdf').replace(P)
 (D/'draft.json').replace(D/'panels.json')
 print('OK',P.name,len(layout),'panels',len(seen),'source masters')

