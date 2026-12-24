from pack import *
r={}
for k in L:
 a=rgb(KIT/path(k));h=a.getchannel('R')
 def rows(l,t,u,b,threshold):
  ns=[j for j in range(t,b)if sum(a.getpixel((i,j))[0]>threshold for i in range(l,u))>=3]
  return [min(ns),max(ns)]if ns else None
 r[k]={'label':rows(120,55,163,75,145),'count':rows(631,55,725,75,145),'series':rows(112,1050,289,1070,96)}
print('Lots with indicator pixels outside guide', {label:sum(v[label]is not None for v in r.values())for label in r[L[0]]})
print('examples',r['l001'],r['l027'])
dump(D/'lot-edges.json',r)
