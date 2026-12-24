from profiles import *
def word(im):
 q,f,G=info(im)
 offset=q[0]-1031
 assert offset in [0,3,6,9,12]
 # Fixed trim, fixed type. These spaces are between the title and its illustration,
 # the artwork and the stats, and the base of the facts and the footer.
 c=[max(u,key=lambda t:t[1]-t[0],default=(0,0)) for u in G[:5]]
 c[1]=(c[1][0],min(c[1][1],201-offset//2))
 c[4]=(c[4][0],min(c[4][1],471))
 counts=[max(0,y-x-z)for (x,y),z in zip(c,[4,5,4,4,4])]
 start=15+offset
 end=f[1][0]-1049
 foot=[t for t in G[5]if t[0]>=1007 and t[1]<=q[0]-4]
 out=[max(0,v-u-4) for u,v in foot]
 return offset,start,end,c,counts,foot,out
def lot(im):
 f=dark(im,110,342,1022,1079,90)
 offset=f[0][0]-1038
 g=[(x,y)for x,y in bands(im,98,734,114,1049,125)if y-x>=7]
 return offset,g
if __name__=='__main__':
 for i in range(1,91):
  im=Image.open(Path('build01')/f'w{i:03}.png')
  o,s,e,c,counts,foot,out=word(im)
  if sum(counts)<s or sum(out)+7<e or i in [3,32,34,36,76,90]:print(i,o,s,e,c,counts,sum(counts)-s,foot,out,sum(out)+7-e)
 for i in range(1,31):
  im=Image.open(Path('../print-prep-03/run01/frame')/f'l{i:03}.png')
  v,g=lot(im)
  if i in (1,2,15,16,27,28) or sum(b-a-6 for a,b in g)<54:print('L',i,v,g)
