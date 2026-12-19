from word import *
for k in ['w003','w004']:
 im,h,tiles,rep,cc,hc=samples(k)
 for g in [15,20]:
  for v in 'ABC':
   try:
    p=plan_for(k,g,v)
    out,trace=reflow(im,p,cc+hc)
    out,rec,gaps,marks=set_play(out,positions(k,g,v,h,tiles,p),g,v,p)
    fields=panels(k,controls(k)[1],im,out,p,v)
    print(k,g,v,gaps,[(o['role'],o['dst']) for o in fields[8:12]] if v=='A' else '')
    out.save('work/'+k+str(g)+v+'.png')
   except Exception as e:print('HELD',k,g,v,type(e),e)
