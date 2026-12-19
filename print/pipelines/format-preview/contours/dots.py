from originals import *
def inspect():
 cells=[]
 for k in sorted(plans):
  if plans[k]['15']['reason'] not in ('geometry','height','touching dot'):continue
  im=get(k,True);d,p,u=read_lines(k,im)
  for i,row in enumerate(u[:-1]):
   b=d['rows'][i]['base'];nextB=d['rows'][i+1]['base']
   band=[z for z in row if z[3]>b+5 and height(z)>8]
   below=[z for z in u[i+1] if z[1]>b+7 and z[1]<nextB-9 and z[2]-z[0]<17 and z[3]>=nextB-2]
   flag=[(z,e) for z in band for e in below if e[0]-1<=z[2] and e[2]+1>=z[0] and e[1]-z[3]<5]
   for z,e in flag:
    cells.append((k,(e[0]+e[2])//2,e[1]))
  for z in u[-1]:
   if z[3]>=770:
    cells.append((k,(z[2]+z[0])//2,769))
 cells=sorted(set(cells));print(len(cells),'spots')
 tile=Image.new('RGB',(1560,174*math.ceil(len(cells)/8)),'white')
 for i,(k,x,y) in enumerate(cells):
  l=i%8*195;b=i//8*174
  ImageDraw.Draw(tile).text((l+3,b+1),f'{k} x{x} y{y}',fill='black')
  tile.paste(get(k,True).crop((x-24,y-19,x+24,y+19)).resize((192,152),Image.Resampling.NEAREST),(l,b+17))
 tile.save('dots.png')
if __name__=='__main__':inspect()
