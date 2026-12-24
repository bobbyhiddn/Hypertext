from lotstudy import *
from samples import previews
img=Image.new('RGB',(3*660,3*560))
for i,k in enumerate(['l002','l006','l016','l019','l020','l026','l027','l028','l030']):
 im=get(k)
 p=lot(k,im,1.2)
 print(k,p['reason'],p['space'],p['body'][3:])
 img.paste(previews(im,p).crop((48,194,708,754)),(i%3*660,i//3*560))
img.save(out/'lot1.png')
for f in (1.15,1.2):
 s=Counter()
 for k in lots:
  p=lot(k,get(k),f);s[p['reason']]+=1
 print(f,s)
