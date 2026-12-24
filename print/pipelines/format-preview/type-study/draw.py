from layout import *
import io
def colour(c,hex):
 c.set_source_rgb(*(v/255 for v in bytes.fromhex(hex[1:])))
def master(k):
 im=trim(k)
 buf=io.BytesIO();im.save(buf,format='PNG',compress_level=1);buf.seek(0)
 return cairo.ImageSurface.create_from_png(buf)
@lru_cache(None)
def atlas():return cairo.ImageSurface.create_from_png('checks/icons.png')
def render(c,img,ops):
 c.save()
 c.rectangle(0,0,750,1050);c.clip()
 c.set_source_surface(img,0,0);c.paint()
 c.select_font_face(FONT);c.set_font_options(opts)
 for op in ops:
  c.save()
  if op[0]=='r':
   _,x,y,w,h,color=op
   colour(c,color);c.rectangle(x,y,w,h);c.fill()
  elif op[0] in ('i','s'):
   _,x,y,w,h,dx,dy=op
   c.set_antialias(cairo.ANTIALIAS_NONE);c.rectangle(dx,dy,w,h);c.clip();c.set_source_surface(img if op[0]=='i' else atlas(),dx-x,dy-y);c.paint()
  else:
   _,s,x,y,q,color=op
   colour(c,color);c.translate(x,y);c.scale(q,q);c.set_font_size(1000);c.move_to(0,0)
   for ch in s:
    c.text_path(ch)
   c.fill()
  c.restore()
 c.restore()
def crops(keys,filename,top,ht,width=750,cols=2,ratios=['20']):
 rec=json.loads(Path('checks/plan.json').read_text())
 hh=math.ceil(ht*width/750);sc=width/750
 surf=cairo.ImageSurface(cairo.FORMAT_RGB24,width*cols,(hh+24)*math.ceil(len(keys)*len(ratios)/cols))
 c=cairo.Context(surf);colour(c,navy);c.paint();i=0
 for key in keys:
  im=master(key)
  for pct in ratios:
   c.save();c.translate(i%cols*width,i//cols*(hh+24));i+=1
   colour(c,ivory);c.set_font_size(14);c.move_to(18,17);c.show_text('TYPE PROOF    /    '+ref[key]['title']+'    /    '+('+'+pct+'%' if pct else 'Christmas'))
   c.translate(0,24);c.rectangle(0,0,width,hh);c.clip();c.scale(sc,sc);c.translate(0,-top)
   render(c,im,rec[key][pct]['op'] if pct else [])
   c.restore()
 surf.write_to_png('checks/'+filename+'.png')
if __name__=='__main__':
 data,g=build()
 crops(['w003','w004','w006','w023','w065','w033'], 'words',365,375,620,3,['','15','20'])
 crops(['l002','l016','l019','l024','l026','l027','l028','l030'],'lots-test',180,585,665,2)
