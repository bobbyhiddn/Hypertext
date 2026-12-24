"""Make comparison sheets only. Every card is sampled from its own verified raster."""
from source import *
import io,cairo
plan=json.loads((out/'plan.json').read_text())
pages=[('w003','w004'),('l002','l027'),('w002','w038'),('l016','l019')]
names={'w003':'Mighty','w004':'Scatter','l002':'Pentateuch','l027':'Creation','w002':'Build','w038':'Sodom','l016':'Assembly','l019':'Chorus'}
captions={'w003':'Follow the two players and the LORE condition.','w004':'Find the card type and the CONTEXT threshold.','l002':'Read the five types and both Letter values.','l027':'Find the extra pair and distinguish the rewards.','w002':'Can you follow both actions at arm’s length?','w038':'Check the cost and both destinations.','l016':'Read both sets of three without losing the braces.','l019':'Inspect the two neighboring ADJECTIVE slots.'}
DOC='Hypertext-Original-Lettering.pdf'
navy='#182a45';ink='#202b3b';sage='#14584e';gold='#895719';rule='#b29461';rust='#94382a'
status={'':'Within frame','joined':'Lines touch','height':'Too tall to reflow','uncertain':'No safe break','diagram':'Diagram too wide','symbols':'Check symbols','spacing':'Check spaces','ribbon':'Tight ribbon'}
def paint(c,h):
 c.set_source_rgb(*(v/255 for v in bytes.fromhex(h[1:])))
def source(im):
 buf=io.BytesIO();im.save(buf,format='PNG');buf.seek(0)
 return cairo.ImageSurface.create_from_png(buf)
def render(c,img,ops):
 c.save();c.set_antialias(cairo.ANTIALIAS_NONE)
 c.rectangle(0,0,750,1050);c.clip();c.set_source_surface(img,0,0);c.paint()
 for a,b,r,s,x,y,w,h in ops:
  c.save();c.rectangle(x,y,w,h);c.clip();c.translate(x,y);c.scale(w/(r-a),h/(s-b));c.set_source_surface(img,-a,-b)
  c.get_source().set_filter(cairo.FILTER_BILINEAR);c.paint();c.restore()
 c.restore()
def create(pdf=DOC):
 surf=cairo.PDFSurface(pdf,612,792);c=cairo.Context(surf)
 surf.set_metadata(cairo.PDF_METADATA_TITLE,'Hypertext   •   Original lettering at print size')
 surf.set_metadata(cairo.PDF_METADATA_AUTHOR,'Hypertext')
 def txt(x,y,s,z=10,k=navy,bold=False,align=0,serif=False,limit=564):
  c.save();c.select_font_face('Liberation Serif' if serif else 'Liberation Sans',cairo.FONT_SLANT_NORMAL,cairo.FONT_WEIGHT_BOLD if bold else cairo.FONT_WEIGHT_NORMAL)
  c.set_font_size(z);paint(c,k)
  a=c.text_extents(s).x_advance;x-=a*align
  assert a<=limit and x>=22 and x+a<=590,(s,a,limit)
  c.move_to(x,y);c.show_text(s);c.restore()
 def line(x,y,u,v,t=.6,k=rule):
  paint(c,k);c.set_line_width(t);c.move_to(x,y);c.line_to(u,v);c.stroke()
 for i,keys in enumerate(pages):
  txt(24,29,'H Y P E R T E X T      /      C H R I S T M A S',9,gold,True)
  txt(588,29,'LETTERING STUDY      •      '+str(i+1)+'  /  4',9,gold,True,1)
  txt(24,54,['Where the lines touch','Read the rewards','How much room is left?','Read the combinations'][i],20,navy,True,0,True)
  txt(24,72,'Print on US Letter at 100% or Actual size. Turn off Fit to page. Each card measures 2½ × 3½ inches.',10)
  line(24,83,588,83)
  for j,k in enumerate(keys):
   y=132+315*j
   assert names[k].upper()==cards[k]['label'].upper(),(k,cards[k]['label'])
   txt(24,y-30,names[k],15,navy,True,0,True)
   txt(588,y-30,captions[k],10,ink,False,1,False,378)
   img=source(get(k))
   for n,pct in enumerate(['','15','20']):
    p=plan[k].get(pct);x=24+n*192
    label='Christmas' if not pct else '+'+pct+'%   /   '+status[p['reason']]
    txt(x+90,y-10,label,9.5,(rust if p['reason'] else sage) if pct else navy,True,.5,False,180)
    c.save();c.translate(x,y);c.scale(.24,.24);render(c,img,p['op'] if p else []);c.restore()
   if not j:line(24,396,588,396)
  line(24,712,588,712)
  txt(24,736,'2 inches    /    50.8 mm',10,navy,True)
  line(24,751,168,751,1,navy)
  for h in range(17):
   x=24+9*h;t=6 if h%8==0 else 4 if h%4==0 else 2
   line(x,751-t,x,751+t,.7,navy)
  txt(190,733,'Measure the line first. Read a private hand from your usual seat.',10,navy,True,limit=397)
  txt(190,749,'Text across a border shows overflow at the requested size. It fails the fit test.',9.5,ink,limit=397)
  txt(190,763,'The deck is unchanged. These sheets test the original printed letter shapes.',9.5,ink,limit=397)
  c.show_page()
 surf.finish()
 print(pdf,Path(pdf).stat().st_size)
if __name__=='__main__':create()
