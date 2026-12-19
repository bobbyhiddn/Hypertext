from pack import *
F=P/'format-preview'
studies=read(F/'matched-01/cards.json')['cases']
out=[]
for i,k in enumerate(W):
 q=read(D/f'printA/checks/{k}.json')
 sizes=[]
 for m,gain in [('F15',15),('F20',20),('printed',20)]:
  if m!='printed':
   e=studies[m][i];assert e['id']==k and e['ability']==q['card']['ABILITY_TEXT']
   file=F/e['source']/(e['stem']+'.json')
   assert file_sha(file)==e['ledger']
   z=read(file);lines=z.get('tiles',z.get('records'))
  else:lines=q['ability']
  letters=[u for ln in lines for u in ln]
  assert all(abs(t['scale']-(1+gain/100))<.0001 for t in letters)
  assert ' '.join(t['word'] for t in letters[1:])==q['card']['ABILITY_TEXT']
  def h(box):
   return round(box[3]*1034/1536)-round(box[1]*1034/1536)
  from statistics import median
  sizes.append([h(letters[0][key])for key in ['original','placed']]+[median(h(t[key])for t in letters[1:])for key in ['original','placed']])
 assert all(s[1]>s[0] and s[3]>s[2]for s in sizes),(k,sizes)
 out.append([k,src[k]['label'],sizes[2][0],*[x[1]for x in sizes],sizes[2][2],*[x[3]for x in sizes],q['geometry']['axis']])
with (D/'Word-measurements.csv').open('w',newline='')as f:
 w=csv.writer(f);w.writerow(['ID','Word','Heading 100%','Heading 115%','Heading 120% control','Heading in proof','Median word 100%','Median word 115%','Median word 120% control','Median word in proof','Straight divider x on 1024 master'])
 w.writerows(out)
print(len(out),'Word scales checked at 300 ppi',out[:3])
