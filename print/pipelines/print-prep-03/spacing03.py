"""Additional source-profile floors from the four studies, within the same rails."""
def optical(k,qt,lines):
 # Deltas move lines within their panel. No divider or type size moves.
 # Match both the original-profile measurements and the resegmented bounds.
 moves={'w003':[[0,0,0],[-3,-4,-5]],'w004':[[0,-1,-3,-6],[-2,-3,-4]],'w065':[[0,0,0],[-2,-3]]}
 if k not in moves:return qt
 for section,shifts in zip(lines,moves[k],strict=True):
  for box,dy in zip(section['rows'],shifts,strict=True):
   box[1]+=dy;box[3]+=dy
 if k=='w065':
  lines[1]['rows'][0][0]-=3
 def shift(z,x,y,tag,g):
  j,i,n=map(int,tag[1:].split('.'));dy=moves[k][j//2][i]
  return z,x-3*int(k=='w065' and tag=='v3.0.0'),y+dy,tag,g
 return [shift(*item)for item in qt]
