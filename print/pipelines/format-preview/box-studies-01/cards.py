import sys
from pathlib import Path
here=Path(__file__).resolve().parent
sys.path.insert(0,str(here.parent/'template-02'))
from export import *
from PIL import ImageDraw
S=1.15
# End tokens, measured from canonical reading order. The break precedes
# the new action on MIGHTY and the conditional on SCATTER.
plans={'w003':([7,15,28,36],[6,15],[28,36],[3,6,10,15],[20,24,28,32,36],493),
       'w004':([14,26,36,46],[9,19,29],[37,46],[4,11,16,22,29],[34,37,40,43,46],577)}
def design(k,v,d):
 im,h,t,rep,cc,hc=samples(k)
 rec=read(root/'draft01'/(k+'-20A.json'))
 base=Image.open(root/'draft01'/(k+'-20A-native.png')).convert('RGB')
 require(pixels(base)==rec['native'] and rec['source']==edition[k])
 c=trivia.print_record(read((R/edition[k]['source']).parents[1]/'card.json'))['content']
 y=rec['panel'][1]+3
 out=base.copy()
 pen=ImageDraw.Draw(out)
 ink='#664025';edge='#A57131';gold='#DCAA54';light='#FFF4D9'
 def panel(l,b,r,e,col):
  pen.rectangle((l,b,r,e),fill=ink)
  pen.rectangle((l+2,b+2,r-2,e-2),fill=gold)
  pen.rectangle((l+4,b+4,r-4,e-4),fill=col)
  for x in (l+4,r-4):
   for a in (b+4,e-4):pen.polygon([(x-4,a),(x,a-4),(x+4,a),(x,a+4)],fill=ink)
 def title(l,r,top):
  for a,b in [(l+11,(l+r)//2-100),((l+r)//2+100,r-11)]:
   pen.line((a,top+15,b,top+15),edge,2)
   for x in [a,b]:pen.polygon([(x-4,top+15),(x,top+11),(x+4,top+15),(x,top+19)],edge)
 def stripe(a,b,r,e):
  pen.rectangle((a,b,r,e),fill=edge)
  pen.rectangle((a+2,b+2,r-2,e-2),fill='#F7D897')
 rows=[];gaps=[];regions=[]
 def block(start,ends,l,b,r,e,header=False,inline=False,center=False):
  lines=[t[a:z] for a,z in pairwise([start]+ends)]
  heading=dict(h,base=h['b'][3])
  if header: lines.insert(0,[heading])
  if inline:lines[0]=[heading]+lines[0]
  asc=lambda row:max(u['base']-u['b'][1] for u in row)*S
  desc=lambda row:max(u['b'][3]-u['base'] for u in row)*S
  first=b+asc(lines[0]);last=e-desc(lines[-1]);pos=[]
  for i,line in enumerate(lines):
   widths=[(u['b'][2]-u['b'][0])*S for u in line]
   space=[26 if j==0 and i==0 and inline else 9.4 for j in range(len(line)-1)]
   w=sum(widths)+sum(space)
   require(w<=r-l,k,v,i,w,r-l,[u.get('token') for u in line])
   x=(l+r-w)/2 if center or (i==0 and header) else l
   baseline=first+(last-first)*i/(len(lines)-1)
   if v=="F" and k=="w004" and start==0 and i==3:baseline-=3
   row=[]
   for u,w,sep in zip(line,widths,space+[0]):
    row.append((u,x,baseline+(u['b'][1]-u['base'])*S))
    x+=w+sep
   pos.append(row)
  if inline:
   x=int(pos[0][0][1]);yp=round(pos[0][0][2])
   stripe(x-10,yp-4,x+round(heading['tile'].width*S)-2,yp+round((h['b'][3]-h['b'][1])*S)+4)
  if header:title(l,r,b)
  placed,clear,bounds=draw(out,pos,15)
  require(min(clear)>=4,k,v,clear,bounds)
  require(all(l-2<=a and q<=r+2 and b-2<=j and z<=e+2 for a,j,q,z in bounds),bounds)
  rows.extend(placed);gaps.extend(clear);regions.append([l,b,r,e])
 a,u,z,i,j,cut=plans[k]
 if v=='D':
  panel(57,637,979,y,light)
  pen.rectangle((63,643,973,682),fill='#F6DAA5')
  pen.line((63,682,973,682),edge,2)
  block(0,a,84,648,952,y-10,header=True)
 elif v=='E':
  mid=637+round((y-637)*len(u)/(len(u)+len(z)))
  panel(57,637,979,mid-1,light)
  panel(57,mid,979,y,'#FFEDC1')
  block(0,u,91,649,945,mid-10,inline=True)
  block(u[-1],z,91,mid+7,945,y-8)
 else:
  panel(57,637,cut-1,y,light)
  panel(cut,637,979,y,'#FFEDC1')
  block(0,i,79,649,cut-20,y-7,header=(k=='w003'),inline=k=='w004')
  block(i[-1],j,cut+18,647,958,y-7)
 flat=[q for line in rows for q in line]
 require(' '.join(q['word'] for q in flat[1:])==c['ABILITY_TEXT'] and [q['index'] for q in flat]==[None,*range(len(t))])
 require(all(q['scale']==S for q in flat))
 checkroles(im,out,rec['fields']);fit_roles(rec['fields'])
 facts,clear=check_ink(k,im,out,c,rec['fields'])
 require(pixels(out.crop((0,y+1,1024,1536)))==pixels(base.crop((0,y+1,1024,1536))))
 l,b,r,e=ImageChops.difference(out,im).getbbox()
 require(43<=l and b>=625 and r<=993 and e<=1458)
 trim=cropprint(print_fit(out));original=cropprint(print_fit(im))
 require(pixels(original)==pixels(Image.open(root/'draft01'/(k+'-original.png'))))
 require(pixels(trim.crop((0,590,750,1050)))==pixels(Image.open(root/'draft01'/(k+'-20A.png')).crop((0,590,750,1050))))
 print(k,v,min(gaps),regions)
 trim.save(d/(k+v+'.png'),dpi=(300,300))
 write(d/(k+v+'.json'),dict(regions=regions,source=rec['source'],fields=rec['fields'],contacts=rep,tiles=rows,clearance=gaps,facts=facts,below_trivia=clear,native=pixels(out),trim=pixels(trim),physical=None,approved=False))
if __name__=='__main__':
 d=here/sys.argv[1];d.mkdir()
 for k in plans:
  for v in 'DEF':
   try:design(k,v,d)
   except ValueError as ex:print('held',k,v,ex)
