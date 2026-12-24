"""Single-sheet home proof. Read all comparison cells from checked files."""
from inputs import *
rl_config.useA85=0
rl_config.invariant=1
name='Hypertext-Print-Scale.pdf'
N='#182D46';O='#855522';G='#126154';S='#384F61';L='#B1BFC2'
def build(folder):
 pics,info=sources()
 folder.mkdir()
 path=folder/name
 c=Canvas(str(path),pagesize=(792,612),pageCompression=0,invariant=1,pdfVersion=(1,7))
 c.setTitle('Hypertext | MIGHTY and SCATTER at print size')
 c.setSubject('Same cut size across the old print, the corrected frame and the column study.')
 c.setAuthor('Hypertext')
 c.setViewerPreference('PrintScaling','None')
 def line(x0,y0,x1,y1,col,w):
  c.setLineWidth(w);c.setStrokeColor(HexColor(col));c.line(x0,y0,x1,y1)
 def label(x,y,txt,size=11,face='Helvetica',col=N,limit=144):
  width=stringWidth(txt,face,size)
  check(width<=limit and x>=26 and x+width<=766 and y>=25 and y+size<=589,txt,width)
  c.setFillColor(HexColor(col));c.setFont(face,size);c.drawString(x,y,txt)
 def ticks(x,y):
  for i,s in [(x,-1),(x+180,1)]:
   for j,t in [(y,-1),(y+252,1)]:
    line(i+s*2,j,i+s*5,j,S,.45)
    line(i,j+t*2,i,j+t*5,S,.45)
 coords=[]
 for j,(x,title,tone) in enumerate([(30,'01    Old print',N),(222,'02    Thinner border',O),(414,'03    New columns',G)]):
  label(x,576,title,12,'Helvetica-Bold',tone,180)
 for n,y in [(3,312),(4,48)]:
  for j,x in enumerate((30,222,414)):
   im=pics[n][j];check(im.size==trim)
   c.drawImage(ImageReader(im),x,y,180,252,mask=None)
   ticks(x,y);coords.append([n,j,x,y,data(im)])
 label(30,26,'MIGHTY above    /    SCATTER below',10,'Helvetica-Bold',N,221)
 label(246,26,'Each card measures 2½ × 3½ inches between the cut marks.',10.5,'Helvetica',S,350)
 line(606,48,606,564,L,.55)
 label(618,576,'H Y P E R T E X T',10,'Helvetica-Bold',G)
 label(618,535,'Same cut,',25,'Times-Bold')
 label(618,509,'larger type',25,'Times-Bold')
 line(618,493,762,493,O,1.25)
 def note(y,title,body,col):
  label(618,y,title,11.5,'Helvetica-Bold',col)
  for j,txt in enumerate(body):label(618,y-19-14*j,txt,10.75,'Helvetica',S)
 note(467,'01    Old print',['The old file added a border','around the existing frame.','That shrank every line.'],N)
 note(379,'02    Thinner border',['Compare the number, title','and bottom line. The whole','face is about 6% larger','in each direction.'],O)
 note(277,'03    New columns',['The ability gets another','20%. The verses and notes','keep the size in column 2.','Check the small references','at your usual distance.'],G)
 line(618,179,762,179,L,.6)
 label(618,157,'Check the scale',12,'Helvetica-Bold',N)
 for j,t in enumerate(['US Letter, landscape.','Choose Actual size (100%).','Turn off Fit to page.','Measure between the end','marks before cutting.']):
  label(618,139-14*j,t,10.75,'Helvetica',S)
 line(618,60,762,60,G,1)
 for x in range(618,763,9):
  tall=6 if (x-618)%72==0 else 3 if (x-618)%36==0 else 2
  line(x,60-tall,x,60+tall,G,1 if tall==6 else .55)
 label(636,37,'2 inches  /  50.8 mm',11,'Helvetica-Bold',G)
 c.showPage();c.save()
 info.update(sheet=name,positions=coords,sha256=digest(path),cut_pt=[180,252],sample_ppi=[300,300],printed=None)
 (folder/'geometry.json').write_text(json.dumps(info,indent=2,sort_keys=True)+'\n')
 print(name,path.stat().st_size,info['sha256'][:16])
if __name__=='__main__':build(D/sys.argv[1])

