"""Import the measured baseline and paint logic from the sealed pilots by counted edits."""
from units import *
src=previous/'action.py'
require(digest(src)==read(previous/'manifest.json')['deck-03/action.py'])
s=src.read_text()
body="from layout4 import *\n"+s[s.index('def makeblock'):s.index('def blocks')]
body+="""
def blocks(k,g,v,layout):
 _,a,b,t,x,sp=layout
 if v=='D':return [makeblock(k,g,0,list(a),74,962,'title',True,sp)]
 if v=='E':return [makeblock(k,g,0,list(a),80,956,'lead',False,sp),makeblock(k,g,a[-1],list(b),80,956,'',False,sp)]
 return [makeblock(k,g,0,list(a),78,x-14,t,False,sp),makeblock(k,g,a[-1],list(b),x+14,958,'',False,sp)]
"""
body+=s[s.index('def minimum'):s.index("if __name__")]
for a,b in [
 ('h,ts,proof=extract(k)','h,ts,proof,_=compose(k)'),
 ('def ability(out,k,g,v,limit):\n bb=blocks(k,g,v)','def ability(out,k,g,v,limit,layout,bb):'),
 ('end=max(817,min(830,limit))','end=min(826,limit)'),
 ("x=spec[k]['F'][2]","x=layout[4]"),
 ('contacts=extract(k)[-1]',"layout_spec=layout,contacts=compose(k)[2]"),
 ("p.rectangle((65,642,971,677),'#FBE3B3')","pass"),
 ("if b['style']=='title':\n   for l,r", """if b['style']=='title':
   if v=='D':p.rectangle((66,641,970,round(y+hgt)+2),'#FBE3B3')
   for l,r"""),
 ("required=6 if", "required=7 if"),
 ("list(b),80,956,'',False,sp)","list(b),71 if k=='w057' else 80,965 if k=='w057' else 956,'',False,sp)")]:
 require(body.count(a)==1,a);body=body.replace(a,b)
(root/'paint.py').write_text(body)
