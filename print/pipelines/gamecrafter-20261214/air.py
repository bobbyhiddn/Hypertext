from PIL import Image,ImageChops
from pathlib import Path
from itertools import groupby
def runs(v):
 return [(t[0],t[-1]+1) for val,m in groupby(range(len(v)),key=lambda j:v[j])if val and (t:=list(m))]
def bands(im,x,r,start,end,th=102):
 ch=im.getchannel('R').crop((x,start,r,end))
 return [(start+l,start+t) for l,t in runs([ch.crop((0,i,r-x,i+1)).getextrema()[0]>th for i in range(end-start)]) if t-l>=2]
def desc(n):
 im=Image.open(Path('build01')/('w%03d.png'%n))
 return [bands(im,x,r,lo,hi) for x,r,lo,hi in [(100,738,50,240),(112,730,372,475),(205,590,60,211),(120,704,994,1046)]]
if __name__=='__main__':
 from collections import Counter
 report=[desc(j) for j in range(1,91)]
 for j in (1,2,3,4,21,24,25,36,41,53,70,81,90):print(j,*report[j-1])
 print('lowest horizontal gap sum',sorted([(sum(t-l for col in v[:2]for l,t in col if (t<222 and l>82 or l>=380)),i+1) for i,v in enumerate(report)])[:12])
 print('footer',Counter(q[3][-1]if q[3]else None for q in report).most_common(12))
 print('art',Counter(q[1][0]if q[1]else None for q in report).most_common(12))
