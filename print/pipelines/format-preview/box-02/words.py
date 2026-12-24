from play import play
from learn import *
def make_word(k,g,v):
 im,orig,z,c=load(k)
 out=im.copy()
 substrate(im,out,635,1026)
 a=play(k,g,v,out)
 b=lesson(k,v,out,max(y for l,t,r,y in a['lines']))
 a.update(b)
 return out,a
def probe():
 sheet=Image.new('RGB',(1920,3*432))
 for j,k in enumerate(keys[:-1]):
  for i,v in enumerate('DEF'):
   for g in [15,20]:
    out,z=make_word(k,g,v)
    print(k,g,v,min(z['gaps']),z['below_trivia'],z['spacing'][-1])
    if g==20:
     out.save(base/'work'/(k+v+'.png'))
     card=cropprint(print_fit(out))
     sheet.paste(card.crop((55,420,695,852)),(i*640,j*432))
 sheet.save(base/'work'/'proofs.png')
if __name__=='__main__':probe()
