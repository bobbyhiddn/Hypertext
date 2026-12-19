from words import make_word
from lots import make_lot
from audit import *
def build(k,g,v):
 im,orig,ref,c=load(k)
 out,z=(make_word if k[0]=='w' else make_lot)(k,g,v)
 trim=cropprint(print_fit(out))
 changes=[]
 for master_,candidate,lim in [(im,out,[43,630,993,1458] if c else [44,262,988,871]),
                               (orig,trim,[55,428,705,995] if c else [55,179,705,599])]:
  a,b,r,e=ImageChops.difference(master_,candidate).getbbox()
  require(lim[0]<=a<r<=lim[2] and lim[1]<=b<e<=lim[3],k,g,v,(a,b,r,e),lim)
  changes.append([a,b,r,e])
 checks=audit(k,g,v,out,trim,z)
 z.update(card=k,gain=g,layout=v,source=edition[k],native=pixels(out),trim=pixels(trim),changes=changes,
    audit=checks,approved=False,physical=None,version='Hypertext/boxes-02')
 return out,trim,z
def batch(path=None):
 if path:path.mkdir()
 mosaic=Image.new('RGB',(3*500,4*2*700),'#fff')
 for i,k in enumerate(keys):
  for col,v in enumerate('DEF'):
   for a,g in enumerate([15,20]):
    out,trim,z=build(k,g,v)
    tag=f'{k}-{g}{v}'
    bad=issues(z['audit'])
    if bad:print('held',tag,bad)
    if path:
     require(not bad,tag)
     write(path/(tag+'.json'),z)
     out.save(path/(tag+'-native.png'))
     trim.save(path/(tag+'.png'),dpi=(300,300))
     if g==15 and v=='D':load(k)[1].save(path/(k+'-original.png'),dpi=(300,300))
    mosaic.paste(trim.resize((500,700),Image.Resampling.LANCZOS),(col*500,(i+4*a)*700))
 if not path:mosaic.save(base/'work/all.jpg',quality=94)
 print('checked',24,'records')
if __name__=='__main__':batch(Path(sys.argv[1]) if len(sys.argv)>1 else None)
