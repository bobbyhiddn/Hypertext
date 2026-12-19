from body import *
def previews(im,p,scale=1):
 ret=im.resize((750*scale,1050*scale))
 for a,b,c,d,X,Y,W,H in p['op']:
  box=tuple(round(t*scale) for t in [X,Y,X+W,Y+H]);x,y,u,v=box
  assert 0<=x<u<=750*scale and 0<=y<v<=1050*scale,(box,p)
  ret.paste(im.crop((a,b,c,d)).resize((u-x,v-y),Image.Resampling.LANCZOS),(x,y))
 return ret
if __name__=='__main__':
 sheet=Image.new('RGB',(2*635,5*246),'#ece3d9')
 for i,k in enumerate(['l002','l006','l017','l019','l026','l027','l028','l029','l030','l015']):
  z=get(k)
  sheet.paste(z.crop((61,503,696,749)),(635*(i%2),246*(i//2)))
 sheet.save(out/'slots.png')
 test=Image.new('RGB',(1500,1040))
 for i,k in enumerate(['w003','w004','w038','w005','w089','w002','w001','w006']):
  im=get(k);p=word(k,im,1.2);print(k,p['reason'],p['cuts'],p['op'][-len(p['body'])-1],p['body'][0])
  test.paste(previews(im,p).crop((0,355,750,615)),(750*(i%2),260*(i//2)))
 test.save(out/'first.png')
