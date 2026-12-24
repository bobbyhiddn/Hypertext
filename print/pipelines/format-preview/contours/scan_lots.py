# Native diagram observations. N noun V verb A adjective M name T title, _ untyped.
from originals import *
seen='''_____ NVAMT VVAAT MMVVA MVVNN AAAVN NNNVA VVVMA MMNNT TTANM NNNVT MMMNV AAVNT AAANM ______ ______ MMNNVV NNNMMT VVVAAN NNNNMT AAVVNN MMVVNT VVVAAM AAANNT AAMMVV ______ NVAMT__ NVAMTTT VVVMMNN _______'''.split()
grouped={1:['SAME TYPE ×4','ANY'],15:['SAME TYPE ×4','ANY ×2'],16:['ONE TYPE ×3','ANOTHER TYPE ×3'],26:['SAME TYPE ×5','ANY'],30:['ONE TYPE ×4','ANOTHER TYPE ×3']}
role={'NOUN':'N','VERB':'V','ADJECTIVE':'A','NAME':'M','TITLE':'T'}
def marks(im,k,threshold=125):
 y={'l001':850,'l015':850,'l016':840,'l026':840,'l030':840}.get(k,848)
 c=im.convert('L').crop((112,y-71,922,y+72))
 plus=[]
 for q in components(c,threshold):
  l,t,r,b=bb(q)
  w=r-l;h=b-t
  if not (7<=w<=29 and 8<=h<=30 and .63<=w/h<1.5):continue
  xs=Counter(x for x,v in q);ys=Counter(v for x,v in q)
  a=max(xs,key=xs.get);d=max(ys,key=ys.get)
  if not (xs[a]>=.83*h and ys[d]>=.83*w and l+.21*w<=a<=l+.79*w and t+.2*h<=d<=t+.8*h):continue
  plus.append((112+a,y-71+d,w,h))
 return sorted(plus)
if __name__=='__main__':
 groups=Image.new('RGB',(1740,840),'white')
 for i,s in enumerate(seen,1):
  k=f'l{i:03}';im=get(k,True)
  if i in (1,15):groups.paste(im.crop((80,700,950,1120)),((i==15)*870,0))
  if i==19:groups.paste(im.crop((359,741,794,928)).resize((870,374)),(0,430))
  if i==23:groups.paste(im.crop((359,741,794,928)).resize((870,374)),(870,430))
  found=marks(im,k)
  print(k,lots[k]['gate'].get('plus_count','-'),len(found),found)
 groups.save('corners.png')
def verify():
 rows=[]
 for i,s in enumerate(seen,1):
  k=f'l{i:03}';im=get(k,True)
  spec=lots[k];r=spec['recipe'];n=spec['cards'];gate=spec['gate']
  if r['kind']=='fixed':
   assert ''.join(role[z] for z in r['composition'])==s
   captions=' '.join(r['composition'])
  elif r['kind']=='groups':
   assert set(s)=={'_'} and [g['caption'] for g in r['groups']]==grouped[i] and sum(g['count'] for g in r['groups'])==n
   captions=' / '.join(grouped[i])
  else:
   assert r['kind']=='all_types_plus_pair' and s=='NVAMT__' and k=='l027'
   captions='NOUN VERB ADJECTIVE NAME TITLE / PAIR'
  assert n==len(s)
  from lineage import git,read_blob
  source=cards[k]['source']
  master=cards[k]['source_sha256']
  baseline=spec['sha256']
  assert source==spec['path'] and read_blob('49bdd0e0:'+source)[0]==master
  repair={'l027':'6ff913e6','l028':'1258116b'}.get(k)
  if repair:
   assert read_blob(repair+':'+source)[0]==master and read_blob('6f6c4eb4:'+source)[0]==baseline!=master
  else:assert baseline==master
  m=marks(im,k)
  assert all(len(marks(im,k,cut))==len(m) for cut in (110,140))
  assert len(m)==n-1-(i==19),(i,m)
  # match individual separators to boundaries by their locations
  boundary={5:[267,426,608,768],6:[254,395,514,637,777],7:[233,342,457,567,678,793]}[n]
  if i==26:boundary=[243,378,513,648,783]
  if i==30:boundary=[224,340,456,572,688,804]
  positions=[next((x for x,y,w,h in m if abs(x-a)<17),'MISSING') for a in boundary]
  assert positions.count('MISSING')==int(i==19)
  if k=='l019':assert positions[3]=='MISSING' and gate.get('plus_count')==5
  rows.append([k,spec['name'],n,s,captions,n-1,len(m),' '.join(map(str,positions)),gate.get('plus_count','unreported'),master,baseline,repair or 'same'])
 assert len(rows)==30 and sum(r[2] for r in rows)==170 and sum(r[6] for r in rows)==139
 with open('lot-audit.csv','w') as f:
  w=csv.writer(f);w.writerow(['id','name','slots','visual_order','captions','expected_plus','observed_plus','separator_x_native','manifest_plus','master_sha256','original_manifest_sha256','repair']);w.writerows(rows)
 print('Lot check',len(rows),sum(r[2] for r in rows),'slots, 139/140 plus signs. Missing at CHORUS 4 / 5.')
if __name__=='__main__':verify()
