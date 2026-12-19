from concurrent.futures import ProcessPoolExecutor
import ink04 as b,source,sys
def run(k):
 z,g,p,w=b.DATA[k]=source.load(k)
 try:m=b.make(1,k);r,e=b.check(m)
 except Exception as ex:return k,z['card']['WORD'],repr(ex)
 if e:
  a=m['regions']
  def axis(j):
   B=[m['boxes'][u[0]] for u in g[j]]
   l,t,r,bottom=a[j][:4]
   return [min(x[0]for x in B)-l, min(x[1]for x in B)-t,r-max(x[2]for x in B),bottom-max(x[3]for x in B), bottom-t-b.options(k,j,a[j])[0][0]]
  return k,z['card']['WORD'],e,[axis(j) for j in range(5)]
if __name__=='__main__':
 with ProcessPoolExecutor(max_workers=5) as pool:
  bad=list(filter(bool,pool.map(run,sys.argv[1:] or ['w%03d'%i for i in range(1,91)])))
  print(len(bad),'problems')
  for x in bad:print(*x)
