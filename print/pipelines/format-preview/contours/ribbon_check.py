"""Native print scale. Only measure. Any wider banner requires a new complete Lot."""
from originals import *
def study(k,n):
 im=get(k);(a,gaps),(b,_)=ribbon(k,im)
 f=1+n/100
 gaps=[(x,y) for x,y in gaps if y-x>4]
 assert len(gaps)==3,(k,gaps)
 # Divide only at complete gaps in the first line. Leave the portion value intact.
 for x,y in gaps:
  assert im.crop((x,a[1],y,a[3])).convert('L').getextrema()[1]<131
 parts=[(x,a[1],r,a[3]) for x,r in zip([a[0]]+[y for x,y in gaps],[x for x,y in gaps]+[a[2]])]
 assert sum(width(q) for q in parts)+sum(y-x for x,y in gaps)==width(a)
 # Eight 300dpi pixels between words after scaling. Horizontal bearings unchanged.
 top=sum(width(q) for q in parts)*f+3*8
 low=width(b)*f
 y=height(a)*f+height(b)*f+12
 # Pilot front field and tails stay within existing ribbon span. Preserve the full type.
 span=552 if n==15 else 576
 ends=(624-span)/2
 side=(span-max(top,low))/2
 assert side>=7 and ends>=24 and (104-y)/2>=10,(k,n,side,ends,y)
 return dict(parts=parts,portion=b,line_widths=[round(top,2),round(low,2)],height=y,inner_span=span,
    original_first_width=round(width(a)*f,2),original_field=507,side=round(side,2),tail=ends)
def check():
 results={k:{str(n):study(k,n) for n in [15,20]} for k in sorted(lots)}
 for n in ('15','20'):
  arr=[z[n] for z in results.values()]
  print(n,'raw min,max',min(z['original_first_width'] for z in arr),max(z['original_first_width'] for z in arr),
   'spaced max',max(z['line_widths'][0] for z in arr),'clearance',min(z['side'] for z in arr),'visible ends',arr[0]['tail'])
 (home/'ribbons.json').write_text(json.dumps(results,indent=1))
if __name__=='__main__':check()
