from pixels import *
from PIL import ImageFilter, ImageStat
from statistics import mean
def tr(b):
 a,t,r,d=b
 return [31+round(a*689/1024),8+round(t*1034/1536),31+round(r*689/1024),8+round(d*1034/1536)]
def gray(p):return p.convert('L')
def compare(where):
 log=[]
 for g in (15,20):
  orig=Image.open(base/f'checks/{where}-{g}0.png').convert('RGB')
  for v in 'DEF':
   sample=Image.open(base/f'checks/{where}-{g}{v}.png').convert('RGB')
   truth=trim('w003',g,v)
   require(sample.size==truth.size==orig.size==(750,1050),sample.size,truth.size)
   meta=read(B/f'trial01/w003-{g}{v}.json')
   fields=[e['placed'] for row in meta['tiles'] for e in row]+[e['dst'] for e in meta['fields'] if e['role'].startswith(('ot','nt'))]
   a,b=gray(sample),gray(truth)
   diff=ImageChops.difference(orig,sample)
   diff.paste((0,0,0),(61,431,696,703))
   require(not diff.getbbox(),diff.getbbox())
   missing=[];contrast=[];errors=[]
   for f in fields:
    rect=tr(f)
    ink=b.crop(rect).point(lambda z:255 if z<100 else 0)
    near=a.crop(rect).filter(ImageFilter.MinFilter(5)).point(lambda z:255 if z<152 else 0)
    lost=ImageChops.subtract(ink,near).histogram()[-1]
    extent=a.crop(rect).getextrema()
    missing.append(lost);contrast.append(extent[1]-extent[0])
    errors.append(round(ImageStat.Stat(ImageChops.difference(a.crop(rect),b.crop(rect))).mean[0],2))
   print(g,v,len(fields),sum(missing),min(contrast),max(errors),round(mean(errors),2))
   log.append([g,v,len(fields),sum(missing),min(contrast),max(errors),mean(errors)])
   require(not sum(missing) and min(contrast)>=115 and max(errors)<=60,'preview drift')
 (base/f'checks/{where}-compare.json').write_text(json.dumps(log))
if __name__=='__main__':compare(sys.argv[1])
