from place import *
def test(k,im,z,d,pts,n):
 f=1+int(n)/100
 for tag,a,b,cols in z['cuts']:
  assert all(im.crop((l,a,r,b)).convert('L').getextrema()[0]>=141 for l,r in cols)
  # Any colored stroke outside the tested range? Avoid all rails and check the shoulders.
  edge=[]
  for x in range(71,965):
   if tag=='languages':
    if 497<=x<=539:continue
    if len(cols)==1 and (x<497)!=(cols[0][0]<497):continue
   if any(l<=x<r for l,r in cols):continue
   for y in range(a,b):
    red,g,blue=im.getpixel((x,y))
    if red<94 and red-blue<60:edge.append((x,y))
  assert not edge,(k,tag,a,b,min(edge),max(edge))
 regions=[]
 used=[0]*len(pts)
 mask=Image.new('L',(1024,1536))
 for i,l,t,r,b,X,Y in z['dest']:
  assert 79-1e-5<=X<=X+(r-l)*f<=957.000001
  assert z['area'][0]<=Y<Y+(b-t)*f<=z['area'][1]
  coords=[(a,c) for a,c in pts[i] if l<=a<r and t<=c<b]
  used[i]+=len(coords)
  assert all(mask.getpixel(u)==0 for u in coords)
  ImageDraw.Draw(mask).point(coords,fill=i+1)
  for xx,yy,ww,hh in regions:
   assert min(X+(r-l)*f,xx+ww)-max(X,xx)<.01 or min(Y+(b-t)*f,yy+hh)-max(Y,yy)<.01
  regions.append([X,Y,(r-l)*f,(b-t)*f])
 assert list(map(len,pts))==used
 for j,row in enumerate(pts):
  dest=[q for q in z['dest'] if q[0]==j]
  for a,b in zip(dest,dest[1:]):
   assert b[1]-a[3]>=z.get('gap',6)
   assert not any(a[3]<=x<b[1] for x,y in row)
 # Independent count of the dark cores, including the edges previously outside the crop.
 m=mask.load()
 missed=[]
 for y in range(684-int(k=='w076')*2,775):
  for x in range(65,968):
   if m[x,y]:continue
   r,g,b=im.getpixel((x,y))
   if r<79 and r-b<58: missed.append((x,y))
 assert not missed,(k,len(missed),min(missed),max(missed))
 return mask
def band(k,im,z,mask,n):
 # Visual check of line assignments only. This neutral grid is never used as card art.
 f=1+int(n)/100
 a,b=z['area']
 result=Image.new('RGB',(914,int(b-a+3)),'#fbefda')
 for j,l,t,r,s,X,Y in z['dest']:
  box=(l,t,r,s);paper=im.crop(box)
  layer=mask.crop(box).point(lambda v:255*(v==j+1))
  paper=Image.composite(paper,Image.new('RGB',paper.size,'#fbefda'),layer)
  result.paste(paper.resize((round((r-l)*f),round((s-t)*f)),Image.Resampling.LANCZOS),(round(X)-61,round(Y-a)))
 title=im.crop(z['hero'])
 result.paste(title.resize((round(title.width*f),round(title.height*f))),(round(457-title.width*f/2),round(z['heading_y']-a)))
 return result
if __name__=='__main__':
 plans=json.load(open('word-plan.json'))
 for n in ('15','20'):
  sheets=[];cnt=0
  for k,both in plans.items():
   z=both[n]
   if z['reason']!='geometry':continue
   im=get(k,True);d,pts,units=read_lines(k,im)
   mask=test(k,im,z,d,pts,n);trial=band(k,im,z,mask,n)
   if cnt%20==0:sheets.append(Image.new('RGB',(1600,1880),'#e1e3df'))
   i=cnt%20;x=i%2*800;y=i//2*188
   sheet=sheets[-1];ImageDraw.Draw(sheet).text((x+3,y+2),k,fill='black')
   sheet.paste(trial.resize((764,round(764*trial.height/914)),Image.Resampling.LANCZOS),(x+30,y+2));cnt+=1
  for i,s in enumerate(sheets):s.save(D/f'check-{n}-{i}.png')
  print(n,cnt)

