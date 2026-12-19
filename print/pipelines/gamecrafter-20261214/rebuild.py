from concurrent.futures import ProcessPoolExecutor
import ink04 as b,source,traceback,sys,json
def test(k):
 try:
  b.DATA[k]=source.load(k)
  m=b.make(1,k);report,err=b.check(m)
  assert not err,err[:3]
  if sys.argv[1]!='fit':
   out,trim,z=b.verify(b.source(k),m)
   assert not b.q.c.issues(z['contrast']),b.q.c.issues(z['contrast'])[:2]
   frame=b.q.c.print_fit(out)
   assert frame.size==(825,1125) and frame.crop((37,37,787,1087))==trim
   d=b.D/sys.argv[1];d.mkdir(exist_ok=True)
   assert all(areas[0]<=m['boxes'][n][0] and areas[1]<=m['boxes'][n][1] and areas[2]>=m['boxes'][n][2] and areas[3]>=m['boxes'][n][3] for j,areas in m['regions'].items() for line in m['lines'][j] for n in line)
   ctl=b.Image.new('RGB',frame.size,frame.getpixel((0,0)))
   ctl.paste(out.resize((689,1034),b.Image.Resampling.LANCZOS),(68,45))
   assert ctl==frame
   (d/'native').mkdir(exist_ok=True)
   out.save(d/'native'/(k+'.png'),compress_level=2)
   frame.save(d/(k+'.png'),compress_level=3,dpi=(300,300))
   (d/(k+'.json')).write_text(json.dumps(z,sort_keys=True))
  return (k,'ok')
 except Exception as e:
  return (k,traceback.format_exc().splitlines()[-3:])
if __name__=='__main__':
 with ProcessPoolExecutor(max_workers=5) as pool:
  tests=list(pool.map(test,sys.argv[2:] or ['w%03d'%i for i in range(1,91)]))
 bad=[v for v in tests if v[1]!='ok']
 print('total',len(tests),'bad',len(bad),bad[:20])

 assert not bad,bad[:2]
