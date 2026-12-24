from cc import *
def examine(k):
 im=get(k)
 x,y,u,v=(83,469,676,526)
 if k=='w076':y=468;v=525
 m=im.crop((x,y,u,v)).convert('L')
 counts=valleys(m)
 # Identify full lines from lower-case ink peaks.
 z=[sum(counts[max(0,i-1):i+2])/3 for i in range(len(counts))]
 bands=[(i,j) for i,j in spans([v>max(z)*.25 for v in z]) if j-i>=4]
 centers=[(a+b-1)/2 for a,b in bands]
 zlist=[[] for _ in bands];touch=[];tiny=[]
 for q in components(m,122):
  a,b,c,d=bb(q)
  ix=[i for i,t in enumerate(centers) if b<=t<d]
  if len(ix)>1:touch.append([a+x,b+y,c+x,d+y])
  if len(q)<2:tiny+=q
  zlist[min(range(len(centers)),key=lambda i:abs(centers[i]-(b+d-1)/2))].extend(q)
 boxes=[bb(q) for q in zlist]
 mm=[(r-i,b-j) for i,j,r,b in boxes]
 heights=Counter()
 for q in components(m,112):
  i,j,r,b=bb(q)
  if len(q)>10 and 4<=r-i<=16 and 7<=b-j<=21:heights[b-j]+=1
 peak=max(range(8,15),key=lambda n:heights[n])
 h=median([n for n,vv in heights.items() for _ in range(vv) if abs(n-peak)<=1])
 return dict(bands=bands,boxes=boxes,ext=mm,overlap=touch,available=sum(g[2] for g in paper(im)),height=h,words=len(content(k).split()))
if __name__=='__main__':
 result={}
 for k in cards:
  if k.startswith('w'):
   result[k]=r=examine(k)
   if r['overlap'] or len(r['bands']) not in (2,3) or any(b>24 for a,b in r['ext']) or k in ['w002','w005','w038','w076']:
    print(k, r['bands'],r['ext'],r['overlap'],r['available'])
 print('joins',len([a for a in result.values() if a['overlap']]),'bands',Counter(len(v['bands']) for v in result.values()),'heights',Counter(v['height'] for v in result.values()))
 (out/'census.json').write_text(json.dumps(result,indent=1))
