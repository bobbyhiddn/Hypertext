"""PENTATEUCH has one Chapter and one Portion reward. Preserve all five slots."""
from frames import *
from lot import text_asset,ribbon,diagram
navy='#211F33';plum='#292338';rose='#BC886B';sand='#E8C7A6'
def grid(k,g,v,out,im,ref):
 # Lettering rectangles are defined at verified blanks on the same reward ribbon.
 s=1+g/100
 p=ImageDraw.Draw(out)
 # Carry the original two carved tails and edge shadow. Gain central width
 # from the folds with the same rules as the earlier ribbon comparison.
 m=read(F/f'whole-face-03/run-03/l002-{g}/limits.json')
 parts=ribbon(im,out,g,'A',m,edition[k])
 if v=='D':return parts
 boxes=[[164,340,409,382],[424,340,610,382],[629,340,656,382],[673,340,866,382],
         [216,407,402,450],[414,407,554,450],[567,407,624,450],[636,407,812,450]]
 data=['CHAPTER','VALUE:','8','POINTS','PORTION','VALUE:','1/2','LETTERS']
 require(' '.join(data[:4])=='CHAPTER VALUE: 8 POINTS')
 require(' '.join(data[4:])==ref['fields'][4]['text'])
 for l,r in [(402,414),(554,567),(624,636)]:
  require(im.crop((l,405,r,451)).getchannel('R').getextrema()[1]<=115,'unverified break')
 def trim(l,t,r,b,col):
  for i,c in enumerate((navy,navy,rose,sand,col,col)):
   p.polygon(octagon(l+i,t+i,r-i,b-i,12-i),c)
 records=[]
 def row(ix,l,r,y,space=15,center=True):
  width=sum((boxes[j][2]-boxes[j][0])*s for j in ix)+(len(ix)-1)*space
  require(width<=r-l,v,width,r-l)
  x=(l+r-width)/2 if center else l
  for j in ix:
   b=boxes[j];tag=('chapter-' if j<4 else 'portion-')+str(j%4)
   records.append(text_asset(im,out,b,x,y,s,True,tag,data[j]))
   x+=s*(b[2]-b[0])+space
 if v=='E':
  trim(79,302,952,386,navy);trim(79,387,952,476,plum)
  # Two scan rows. Both values share a separate, right-hand column.
  for a,y in ((0,321),(4,398)):
   row([a,a+1],94,625,y,12,False)
   row([a+2,a+3],641,937,y,12)
   p.line((632,y-4,632,y+56),rose,2)
 else:
  # Left reads top to bottom. Right reads top to bottom. The stripe under
  # VALUE separates each named award from its value without changing order.
  p.rectangle((487,285,540,466),navy)
  for l,r in ((96,513),(517,934)):
   trim(l,263,r,477,navy if l==96 else plum)
   p.line((l+23,393,r-23,393),rose,2)
   gem(p,(l+r)//2,393,2,sand)
  for i,(l,r) in enumerate(((110,500),(530,920))):
   j=4*i
   row([j],l,r,276)
   row([j+1],l,r,335)
   row([j+2,j+3],l,r,398,17)
 fit_roles(records)
 require(' '.join(a['text'] for a in records)==' '.join(data))
 require(max(a['dst'][3] for a in records)<=451)
 return records
def make_lot(k,g,v):
 im,orig,ref,_=load(k)
 out=im.copy();rules=ref['rules']
 require(rules==edition[k]['rules'] and (rules['chapter_value'],rules['visitor_letters'],rules['owner_letters'])==(8,1,2))
 require(not selected[k]['facts'])
 m=read(pinned(F/f'whole-face-03/run-03/l002-{g}/limits.json','inputs'))
 require(m['source_sha256']==edition[k]['source_sha256'] and m['gain']==g)
 rewards=grid(k,g,v,out,im,ref)
 diag=diagram(im,out,k,g,m)
 require([a['text'] for a in diag]==['NOUN','+','VERB','+','ADJECTIVE','+','NAME','+','TITLE'])
 require(all(a['scale']==(1 if a['text']=='+' else 1+g/100) for a in diag))
 require(all(a['scale']==1+g/100 for a in rewards))
 # Keep original script, art, bracket icons, context, trim, and every corner.
 for t,b in [(0,262),(550,824),(870,1536)]:require(pixels(im.crop((0,t,1024,b)))==pixels(out.crop((0,t,1024,b))))
 fixed=ref['fields'][14:]
 require(' '.join(f['text'] for f in fixed[:2])==edition[k]['observed']['verse'])
 require(' '.join(f['text'] for f in fixed[3:])==edition[k]['observed']['context'])
 return out,dict(fields=rewards+diag+fixed,three_facts=[],rules=rules,icons=5,joins=4,verse_and_context_locked=True)
