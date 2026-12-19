from placement import *
from integrity import contrast,check_geometry,safe_breaks
from paint import search,blocks,minimum,ability
def check_ink4(k,g,a,trim):
 h,t,donors,_=compose(k)
 seq=[z for ln in a['records'] for z in ln]
 safe_breaks(a['records'])
 require([z['index'] for z in seq]==[None,*range(len(t))])
 require(' '.join(z['word'] for z in seq[1:])==wordcopy(k)['ABILITY_TEXT'])
 require(a['contacts']==donors and min(a['gaps'])>=4)
 for entry,tr in zip(seq,[h]+t,strict=True):
  require(entry['mask']==tr['digest'] and entry['scale']==1+g/100)
  reg=trimbox(entry['placed']);s=trim.crop(reg)
  require(mask(s,119).histogram()[255]>4,k,'absent',entry['word'])
def render(k,g,v):
 im,pr=original(k);lim=panel_limit(k);z=None
 for i,opt in enumerate(search(k,g,v)):
  if i>64:break
  bb=blocks(k,g,v,opt)
  if minimum(k,g,v,bb)>lim:continue
  out=im.copy();area=[53,635,981,1033]
  out.paste('#FFF6E0',tuple(area))
  z=ability(out,k,g,v,lim,opt,bb);break
 require(z is not None,k,g,v,'no fit',lim)
 top=z['end']+space(k)+2
 art,lines,edges=layers(out,k,v,top)
 ensure_area(im,out,[area])
 trim=cropprint(print_fit(out));ensure_trim(pr,trim,[area])
 fixed=draw_fixed(k,im,pr,out,trim)
 check_ink4(k,g,z,trim)
 audit=contrast(k,im,pr,out,trim,art)
 z['spacing']=check_geometry(k,z,lines,art)
 z.update(card=k,gain=g,layout=v,version='deck-04',approved=False,physical=None,source=edition[k],
   fixed=fixed,fields=[r for f,r in art],lines=lines,edges=edges,areas=[area],audit=audit,
   native=pixels(out),trim=pixels(trim),held=issues(audit))
 return out,trim,z
if __name__=='__main__':
 for k in simple:
  try:
   out,trim,z=render(k,20,'D')
   print(k,z['end'],len(z['fields']),len(z['held']),z['held'][:3])
  except Exception as e:print('hold',k,str(e)[:220])
