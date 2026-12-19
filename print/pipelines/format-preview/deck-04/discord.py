"""DISCORD keeps the interlocked OT text intact. NT runs sit right of its heading."""
from columns import *
def discord(out,k,put,start):
 require(k=='w057')
 title,ot,head,nt=labels(k)
 require(start<=823)
 put(title,442,822,0,0)
 put(ot,99,862,1,1)
 put(head,83,977,2,0)
 ref,parts,space0,ag=pieces(k,3)
 ref['base']=parts[0]['base']
 groups=[[ref]+parts[:5],parts[5:]]
 bounds=[]
 for j,seq in enumerate(groups):
  x=259;baseline=[981,1020][j]
  positions=[]
  for i,t in enumerate(seq):
   y=baseline+t['b'][1]-t['base']
   positions.append([x,y,x+width(t),y+ht(t)])
   put(t,x,y,3,j)
   if i<len(seq)-1:
    nxt=seq[i+1]
    x+=width(t)+(nxt['b'][0]-t['b'][2] if nxt['base']==t['base'] else space0)
  bounds.append(getbb(positions))
 require(max(z[2] for z in bounds)<=963 and bounds[1][1]-bounds[0][3]>=ag,k,bounds)
 rule(ImageDraw.Draw(out),85,952,941)
 return [[[442,822,595,848],[99,862,937,928]],bounds],[[99,937],[259,963]]
