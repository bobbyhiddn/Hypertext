"""A labeled, actual-size comparison at the finished trim. Never write a loose derived face."""
from draw import *
pages=[('w003','w004'),('w065','w006'),('l002','l027'),('w038','l016')]
notes={
 'w003':'Read through the change of player and the Lore condition.',
 'w004':'Keep the card type and the Context threshold together.',
 'w065':'Check the order of the three card movements.',
 'w006':'Find the Complexity threshold and both outcomes.',
 'l002':'Check all five types and the two Letter values.',
 'l027':'Check the five types, the pair and the two Letter values.',
 'w038':'Check the discard symbol and both destinations.',
 'l016':'Identify the two groups of three before reading the values.'}
DOC='Hypertext-Type-Proof.pdf'
def generate(fn=DOC,subset=pages):
 plan=json.loads((dest/'checks/plan.json').read_text())
 pdf=cairo.PDFSurface(str(fn),612,792)
 pdf.set_metadata(cairo.PDF_METADATA_TITLE,'Hypertext  /  Christmas type study')
 pdf.set_metadata(cairo.PDF_METADATA_AUTHOR,'Hypertext')
 c=cairo.Context(pdf)
 def textat(x,y,s,size=10,color=navy,bold=False,align='left',serif=False,maxw=565):
  c.save()
  c.select_font_face('Noto Serif' if serif else 'Noto Sans',cairo.FONT_SLANT_NORMAL,cairo.FONT_WEIGHT_BOLD if bold else cairo.FONT_WEIGHT_NORMAL)
  colour(c,color);c.set_font_size(size)
  w=c.text_extents(s).x_advance
  assert w<maxw,(s,w,maxw)
  x-=w*dict(left=0,center=.5,right=1)[align]
  assert x>=22 and x+w<=590,(x,s,w)
  c.move_to(x,y);c.show_text(s);c.restore()
 def line(x,y,b,e,w=.6,color='#aa9d8b'):
  c.save();colour(c,color);c.set_line_width(w);c.move_to(x,y);c.line_to(b,e);c.stroke();c.restore()
 for num,keys in enumerate(subset):
  textat(24,32,'HYPERTEXT     /     CHRISTMAS     +     TYPE STUDY',9,copper,True)
  textat(588,32,f'PAPER PROOF      {num+1} / {len(subset)}',9,navy,True,'right')
  textat(24,59,'Which size can you read at the table?',18,navy,True,serif=True)
  textat(24,77,'Print on US Letter at 100% or Actual size. Turn off Fit to page. Measure the line below before comparing.',9.6)
  line(24,88,588,88)
  for j,key in enumerate(keys):
   y=136+314*j
   textat(24,y-29,ref[key]['title'],13.5,navy,True,serif=True)
   textat(588,y-29,notes[key],9,navy,False,'right',maxw=413)
   img=master(key)
   for n,(pct,title) in enumerate([('', 'CHRISTMAS'),('15','+15%'),('20','+20%')]):
    x=24+n*192
    textat(x+90,y-9,title,9.5,copper if n==2 else navy,True,'center')
    c.save();c.translate(x,y);c.scale(.24,.24)
    render(c,img,plan[key][pct]['op'] if pct else [])
    c.restore()
   if not j:line(24,y+35+232,588,y+35+232)
  line(24,717,588,717)
  textat(24,739,'2 inches  /  50.8 mm',9,navy,True)
  line(24,755,168,755,1,navy)
  for i in range(17):
   x=24+i*9;t=7 if i%8==0 else 4 if i%4==0 else 2
   line(x,755-t,x,755+t,.8,navy)
  textat(200,737,'Every outline measures 2½ × 3½ inches. Read from your usual seat.',10,navy,True,maxw=388)
  textat(200,753,'The trials change the play text and its layout. The Christmas deck is unchanged.',9.2,navy,maxw=388)
  c.show_page()
 pdf.finish()
 print(fn,Path(fn).stat().st_size)
if __name__=='__main__':
 generate()

