"""DISCORD. Keep the condition and the payoff intact without moving either quotation."""
from register5 import *
from word4 import *
def profile5(line,g):
 a={}
 for tile,u,v in line:
  x,y,im=plot(tile,u,v,1+g/100)
  for i,z in enumerate(im.getchannel('A').tobytes()):
   if z>=95:a.setdefault(x+i%im.width,[]).append(y+i//im.width)
 return {x:(min(s),max(s)+1) for x,s in a.items()}
def pitch5(above,below,air):
 return max(above[x+i][1]-b[0]+air for x,b in below.items() for i in range(-4,5) if x+i in above)
def shift5(line,offset):return [(a,x+offset,y) for a,x,y in line]
def band5(g,layout):
 block=blocks('w057',g,'D',layout[:6])[0]
 _,_,_,style,_,_,d1,d3=layout;require(style=='title')
 for j,dx in [(1,d1),(3,d3)]:block['lines'][j]=shift5(block['lines'][j],dx)
 m=[profile5(row,g) for row in block['lines']]
 bases=[-min(y[0] for y in m[0].values())]
 for j in range(1,4):bases.append(bases[-1]+pitch5(m[j-1],m[j],7 if j==1 else 4))
 block.update(bases=bases,height=bases[-1]+max(y[1] for y in m[-1].values()))
 return [block]
def try5(g,ends,sp):
 layout=[0,ends,[],'title',0,sp]
 try:b=blocks('w057',g,'D',layout)[0]
 except ValueError:return []
 rows=[profile5(l,g) for l in b['lines']]
 top=-min(y[0] for y in rows[0].values())
 first=[];last=[]
 for dx in range(-30,31):
  for j,section in [(1,first),(3,last)]:
   row={i+dx:t for i,t in rows[j].items()}
   if min(row)<75 or max(row)>961:continue
   if j==1:z=top+pitch5(rows[0],row,7)+pitch5(row,rows[2],4)
   else:z=pitch5(rows[2],row,4)+max(v[1] for v in row.values())
   section.append((z,dx))
 return sorted((abs(u)+abs(v),a+d,layout+[u,v]) for a,u in first for d,v in last if a+d<=152)
if __name__=='__main__':
 for g in (15,20):
  for ends in ([8,19,27],[8,17,27],[8,18,27],[11,19,27]):
   opts=[q for n in range(38,29,-1) for q in try5(g,ends,n/4)]
   print(g,ends,sorted(opts)[:2])
