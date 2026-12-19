from pathlib import Path
import sys
D=Path(__file__).resolve().parent
F=D.parent/'contours'
sys.path.insert(0,str(F))
from fit3 import *
def bands(k):
 im=get(k,True)
 p=im.load()
 frames=[]
 for x,X in [(78,961),(88,490),(545,942)]:
  # Ignore gold at the rules and beveled corners, leave full vertical margins there.
  mask=im.crop((x,621,X,1466)).convert('L').point(lambda v:255 if v<141 else 0)
  spans0=[(621+a,621+b) for a,b in spans(mask.getprojection()[1])]
  if x!=78:spans0=[(a,b) for a,b in spans0 if b>1040 and a<1240]
  frames.append(spans0)
 return frames
if __name__=='__main__':
 import json
 for k in ('w003','w005','w006','w010','w013','w021','w035','w052','w054','w085'):
  im=get(k,True)
  b,c,e=budget(k,im)
  print(k,bands(k))
  if k in ('w013','w006'):print(b,c,e)
