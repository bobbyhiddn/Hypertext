"""Detect direct shared ink, diagnostic borderline cases and dot hazards."""
from originals import *
def cross(k,im,ch,cut):
 x=68;y=684-2*(k=='w076')
 m=im.crop((x,y,969,775))
 m=m.convert('L') if ch=='L' else m.getchannel(ch)
 d=cache[k];found=[]
 for c in components(m,cut):
  l,t,r,b=bb(c)
  if b-t<22 or r-l>155:continue
  if sum(t+y<=v<b+y for v in d['centers'])>1:
   found.append([l+x,t+y,r+x,b+y])
 return found
def thresholds():
 result={}
 for k in sorted(plans):
  im=get(k,True);q={}
  for ch,cut in [('R',80),('L',125),('R',156),('L',156),('R',175)]:
   q[ch+str(cut)]=cross(k,im,ch,cut)
  result[k]=q
  if any(q.values()):print(k,plans[k]['15']['reason'],[len(z) for z in q.values()],q['R80'],q['R175'])
 (home/'seams.json').write_text(json.dumps(result,indent=1))
cache=json.loads((prior/'components.json').read_text())
if __name__=='__main__':thresholds()
