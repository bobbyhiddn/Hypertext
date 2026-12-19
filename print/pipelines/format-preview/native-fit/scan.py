from native import *
def native_region(k):
 d=2 if k=='w076' else 0
 return (76,684-d,962,769-d)
def inspect(k,im):
 x,y,X,Y=native_region(k)
 m=im.crop((x,y,X,Y)).convert('L')
 b=stats[k]['bands'];centers=[to_y(469-(k=='w076')+(a+z)/2)-y for a,z in b]
 c=[]
 for cut in [70,118,145,165]:
  joins=[];edge=[]
  for p in components(m,cut):
   i,j,r,s=bb(p)
   if sum(j<=t<s for t in centers)>1:joins.append([i+x,j+y,r+x,s+y])
   if i==0 or j==0 or r==m.width or s==m.height:edge.append([i+x,j+y,r+x,s+y])
  c.append([joins,edge])
 return [centers,c]
def lotscan(k):
 im=get(k,True)
 rg=(120,737,918,924 if k!='l027' else 964)
 m=im.crop(rg).convert('L')
 print(k,'diagram',m.point(lambda v:255*(v<151)).getbbox(),'blank crossing',[(i+rg[0],j+rg[0]) for i,j in spans([not u for u in dark(m,157).getprojection()[0]]) if j-i>=2])
 print('context',groups(im,(141,965,889,1155),115))
 print('top&base',groups(im,(138,666,898,977),102))
if __name__=='__main__':
 z={}
 for k in stats:
  centers,c=inspect(k,get(k,True));z[k]=(centers,c)
  if any(c[i][0] for i in [1,2]) or any(c[1][1]) or len(centers) not in (2,3):
   print(k,centers,[len(j) for j,e in c],c[2][0],'edge',c[1][1][:2],len(c[1][1]))
 print('joins',[sum(bool(c[i][0]) for a,c in z.values()) for i in range(4)],'edge',[sum(bool(c[i][1]) for a,c in z.values()) for i in range(4)])
 (D/'scan.json').write_text(json.dumps(z))
 for k in ['l019','l027','l029']:lotscan(k)

