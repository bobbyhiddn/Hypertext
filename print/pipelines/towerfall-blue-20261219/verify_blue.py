from tower import *
from export import checkguide,turn
from collections import Counter
import io,base64,zipfile
new=D/'Hypertext-Towerfall'
old=H/'towerfall-20261219'/'Hypertext-Towerfall'
def invcheck(k):
 files={f.relative_to(k).as_posix():sha(f) for f in (k/'Upload').rglob('*.png')}
 a=list(csv.DictReader((k/'Inventory.csv').open(encoding='utf-8-sig')))
 rows=[(r[col],r[d]) for r in a for col,d in [('First PNG','SHA256 first'),('Second PNG','SHA256 second')] if r[col] and not (col=='Second PNG' and r['Second field']=='Deck back')]
 assert len(files)==222 and len(rows)==223 and dict(rows)==files and all(files[f]==h for f,h in rows)
 return files
a,b=invcheck(old),invcheck(new)
diff=sorted(k for k in b if a[k]!=b[k])
assert a.keys()==b.keys() and diff==['Upload/Box/Box-Bottom.png','Upload/Box/Insert-Outside.png'],diff
print('Only changed artwork',[(k,b[k][:16]) for k in diff])
for name in ('Top','Bottom','Outside'):checkguide(name)
tray_file=I.open(new/'Upload/Box/Insert-Outside.png').convert('RGB')
lid_file=I.open(new/'Upload/Box/Box-Top.png').convert('RGB')
box_file=I.open(new/'Upload/Box/Box-Bottom.png').convert('RGB')
bottom=I.open(old/'Upload/Box/Box-Bottom.png').convert('RGB')
change=ImageChops.difference(bottom,box_file)
for rect in ((323,940,937,2060),(937,2060,2663,2674)):
 assert change.crop(rect).getbbox()
 change.paste((0,0,0),rect)
assert not change.getbbox()
floor=tray_file.crop((1336,1628,2189,3091))
assert not ImageChops.difference(floor,tray()).getbbox()
master=scaled(back(0),663)
for t,s in [(23,0),(1074,617)]:
 h=608 if not s else master.height-s
 assert not ImageChops.difference(floor.crop((111,t+16,742,t+h-16)),master.crop((16,s+16,647,s+h-16))).getbbox()
assert not ImageChops.difference(floor.crop((0,657,853,806)),ocean(0,853,1463).crop((0,657,853,806))).getbbox()
lid=turn(lid_file.crop((894,906,2706,2094)),270)
assert not ImageChops.difference(lid,faceplate(0,1188,1812)).getbbox()
for title,im in [('Lid',lid_file),('Base',box_file),('Tray',tray_file)]:
 pix=list(im.resize((80,80),lan).getdata())
 navy=sum(b>g+8 and b>r+12 for r,g,b in pix)
 green=sum(g>b+5 and g>r+8 for r,g,b in pix)
 print(title,navy,green)
 assert navy>4000 and green<150
sheet=I.new('RGB',(1792,1130),'#f5eddb')
draw=ImageDraw.Draw(sheet)
ink(sheet,896,78,'HYPERTEXT    /    TOWERFALL',48,'b','#152742',6)
draw.line((68,145,1724,145),fill='#b39658',width=3)
for x,im,caption in [(310,trim(0),'Word card back'),(896,lid,'Box lid'),(1482,floor,'Tarot insert')]:
 im=im.copy();im.thumbnail((506,746),lan);w,h=im.size
 x0=x-w//2;y0=564-h//2
 mask=I.new('L',sheet.size)
 ImageDraw.Draw(mask).rectangle((x0+2,y0+10,x0+w+2,y0+h+10),fill=95)
 sheet.paste('#32261e',(0,0,*sheet.size),mask.filter(ImageFilter.GaussianBlur(12)))
 sheet.paste(im,(x0,y0))
 ink(sheet,x,1030,caption,41,'b','#192d4a')
sheet.save(D/'Hypertext-Blue-Box.jpg',quality=96,subsampling=0)
buf=io.BytesIO()
sheet.resize((512,323),lan).save(buf,format='JPEG',quality=70)
print('THUMB',base64.b64encode(buf.getvalue()).decode())
