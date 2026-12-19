from source import *
from survey import *
def ribbon(k,im):
 rs=[]
 for a,b in [(218,273),(275,320)]:
  x=127
  m=im.crop((x,a,627,b)).convert('L').point(lambda v:255*(v>116))
  i,j,r,s=m.getbbox()
  gs=[(u+x,v+x) for u,v in spans([not z for z in m.getprojection()[0]]) if v-u>=4 and u>=i and v<=r]
  rs.append([[x+i,a+j,r+x,s+a],gs])
 return rs
if __name__=='__main__':
 for k in lots:
  im=get(k);print(k,ribbon(k,im),groups(im,(99,509,657,743),99))
