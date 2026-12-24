"""Hypertext panel options, print study. Run twice from this folder with -B."""
import sys,copy,io,zlib
from pathlib import Path
sys.path.insert(0,'base')
from build import *
from PIL import ImageDraw,ImageFont
opts=['Original','A   Classic','B   Reading','C   Inline']
ink='#182c41'
gold='#976922'
def card(k,v):
 im,h,ts,rep,cc,hc=samples(k)
 data=controls(k)[1]
 p=copy.deepcopy(read(F/'whole-face-02/words.json')[k]['15'])
 require(all(m['overlap']>=.87 and m['coverage']>=.87 and min(r['fraction'] for r in m['matches'])>=.8 for m in rep))
 ref=Image.open(R/edition[k]['print']).convert('RGB')
 require(pixels(print_fit(im))==pixels(ref))
 orig=cropprint(ref)
 if v==3:
  # Restore a little of the space under both references.
  for row in p['reclaim']:
   if row[0] in ['OT','NT'] and row[2]-row[1]>=4:
    back=min(5,row[2]-row[1]-2)
    row[2]-=back
    p['need']-=back
    p['area'][1]-=back
 panel,ledger=reflow(im,p,cc+hc)
 top,end=p['area']
 if v==3:
  ends=[6,15,28,36] if k=='w003' else [9,22,36,46]
  lines=[ts[a:z] for a,z in pairwise([0]+ends)]
  lines[0]=[dict(h,base=h['b'][3])]+lines[0]
  first=top+7+max(t['base']-t['b'][1] for t in lines[0])*1.15
  last=end-7-max(t['b'][3]-t['base'] for t in lines[-1])*1.15
  pos=[]
  for j,line in enumerate(lines):
   widths=[(t['b'][2]-t['b'][0])*1.15 for t in line]
   gaps=[23 if j==i==0 else 9.2 for i in range(len(line))]
   x=518-(sum(widths)+sum(gaps[:-1]))/2
   base=first+j*(last-first)/3
   row=[]
   for t,w,g in zip(line,widths,gaps):
    row.append((t,x,base+(t['b'][1]-t['base'])*1.15))
    x+=w+g
   pos.append(row)
 else:
  pos=layout(k,15,h,ts,p)
  if v==2:
   # Give the reading block one optical margin, without changing advances.
   edge=min(line[0][1] for line in pos[1:])
   pos=[[(t,x-line[0][1]+edge,y) for t,x,y in line] for line in pos]
 def trial(rows):
  out=panel.copy()
  records,gaps,marks=draw(out,rows,15)
  require(min(gaps)>=4 and marks[0][1]-top>=3 and end-marks[-1][3]>=3,gaps,marks)
  require(all(a>=77 and r<=959 and r-a<=878 for a,b,r,d in marks))
  return out,records,gaps,marks
 try:out,rec,gaps,marks=trial(pos)
 except ValueError:
  from itertools import product
  for dy in sorted(product([0,1,-1,2,-2],repeat=len(pos)-2),key=lambda a:sum(map(abs,a))):
   try:
    out,rec,gaps,marks=trial([[(t,x,y+z) for t,x,y in row] for row,z in zip(pos,(0,*dy,0))])
    break
   except ValueError:pass
  else:raise
 flat=[s for row in rec for s in row]
 require([s['index'] for s in flat]==[None]+list(range(len(ts))))
 require(' '.join(s['word'] for s in flat[1:])==data['ABILITY_TEXT'])
 change=ImageChops.difference(im,out).getbbox()
 a,b,r,d=change
 require(43<=a and 625<=b and r<=993 and d<=1458,change)
 trim=cropprint(print_fit(out))
 require(ImageChops.difference(orig,trim).getbbox()[1]>=420)
 return orig,trim,dict(card=k,style=opts[v],source=edition[k],gain=15,plan=p['reclaim'],mapping=ledger,
   data_fields=sorted(data),contacts=rep,strokes=rec,gaps=gaps,marks=marks,bounds=change,native=pixels(out),trim=pixels(trim))
def proof(k,dest):
 imgs=[]
 for v in range(1,4):
  orig,im,log=card(k,v)
  if not imgs:imgs.append(orig)
  imgs.append(im)
  write(dest/(k+str(v)+'.json'),log)
  print(k,v,log['gaps'],log['bounds'],log['trim'][:10])
 require(len(set(map(pixels,imgs)))==4)
 for j,img in enumerate(imgs):img.save(dest/(k+str(j)+'.png'),dpi=(300,300))
 return imgs
def pdf(path,pages):
 objs=[]
 def add(data):
  objs.append(data if isinstance(data,bytes) else data.encode('ascii'))
  return len(objs)
 add('<< /Type /Catalog /Pages 2 0 R >>')
 add('<< /Type /Pages /Count 2 /Kids [3 0 R 6 0 R] >>')
 for n,im in enumerate(pages):
  i=3+3*n
  add(f'<< /Type /Page /Parent 2 0 R /MediaBox [0 0 792 612] /Resources << /XObject << /P {i+2} 0 R >> >> /Contents {i+1} 0 R >>')
  op=b'q 792 0 0 612 0 0 cm /P Do Q'
  add(b'<< /Length %d >>\nstream\n'%len(op)+op+b'\nendstream')
  z=zlib.compress(im.tobytes(),6)
  require(zlib.decompress(z)==im.tobytes())
  add(b'<< /Type /XObject /Subtype /Image /Width 3300 /Height 2550 /ColorSpace /DeviceRGB /BitsPerComponent 8 /Filter /FlateDecode /Length %d >>\nstream\n'%len(z)+z+b'\nendstream')
 stream=io.BytesIO()
 stream.write(b'%PDF-1.4\n%\xd0\xe2\xe3\xe4\n')
 idx=[b'0000000000 65535 f \n']
 for i,s in enumerate(objs,1):
  idx.append(b'%010d 00000 n \n'%stream.tell())
  stream.write(b'%d 0 obj\n'%i+s+b'\nendobj\n')
 off=stream.tell()
 stream.write(b'xref\n0 %d\n'%len(idx)+b''.join(idx)+b'trailer\n<< /Size %d /Root 1 0 R >>\nstartxref\n%d\n%%%%EOF\n'%(len(idx),off))
 path.write_bytes(stream.getvalue())
def label(im,xy,s,n,color=ink):
 try:font=ImageFont.load_default(size=n)
 except TypeError:font=ImageFont.load_default()
 ImageDraw.Draw(im).text(xy,s,font=font,fill=color)
def sheet(k,imgs,dest):
 name=edition[k]['label']
 page=Image.new('RGB',(3300,2550),'white')
 label(page,(90,65),'HYPERTEXT   /   '+name+'     +15%     /     Layout study',58)
 label(page,(90,155),'Print at 100% on US Letter landscape. Check the two-inch line. These are review copies.',35)
 ImageDraw.Draw(page).rectangle((2600,169,3199,177),fill=ink)
 strip=Image.new('RGB',(1040,1250),'#f8f5ed')
 label(strip,(44,27),name+'    /    Play text +15%',36)
 notes=['Christmas print','Centered lines','One left margin','Heading on line one']
 for i,im in enumerate(imgs):
  x=90+790*i
  label(page,(x,263),opts[i],44,gold)
  label(page,(x,326),notes[i],33)
  page.paste(im,(x,395))
  require(pixels(page.crop((x,395,x+750,1445)))==pixels(im))
  y=102+284*i
  label(strip,(44,y),opts[i]+'     /     '+notes[i],26,ink)
  strip.paste(im.crop((25,408,725,576)).resize((952,228),Image.Resampling.LANCZOS),(44,y+38))
 for i,im in enumerate(imgs):
  x=90+1580*(i%2);y=1518+441*(i//2)
  label(page,(x,y),opts[i]+'    /    Detail at 2x',33,gold)
  page.paste(im.crop((0,404,750,586)).resize((1500,364),Image.Resampling.LANCZOS),(x,y+51))
 label(page,(90,2425),'Original letter shapes from the same card. Check joined letters and spacing on paper before choosing a layout.',31)
 strip.save(dest/(name+'-options.png'))
 return page
if __name__=='__main__':
 dest=Path(sys.argv[1])
 dest.mkdir()
 pages=[sheet(k,proof(k,dest),dest) for k in ['w003','w004']]
 pdf(dest/'Hypertext-panel-options.pdf',pages)

