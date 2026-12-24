from census import *
def bands(k,im):
 # Between the inner bevel and the rule (darkest edges separately verified).
 d=2 if k=='w076' else 0
 b=(81,469-(d//2),679,527-d)
 return b,im.crop(b).convert('L')
def belt(k):
 im=get(k)
 box,m=bands(k,im);v=valleys(m)
 a,b,c,d=box
 black=dark(m,105)
 return ([(i+a,j+a) for i,j in []],tuple(black.getbbox()),[(i+b,j+b) for i,j in spans(black.getprojection()[1]) if j-i>=3],v[-3:],v[:2])
if __name__=='__main__':
 z=json.loads((out/'census.json').read_text());l=[]
 for k in z:
  t,box,g,b,a=belt(k);l.append(len(g));x,y,u,v=box
  if x<2 or u>=597 or max(a)>0 or b[-1] or len(g)!=len(z[k]['bands']) or k in ('w002','w003','w004','w006','w038','w076'):
   print(k,box,g,b,a, '*' if z[k]['overlap'] else '')
 print(Counter(l))
