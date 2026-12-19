"""Verify navigation, original pilots, evidence, inventory, and press against each other."""
from press import *
import re
from html.parser import HTMLParser
class Index(HTMLParser):
 def __init__(self):
  super().__init__(); self.links=[];self.gold=[]
 def handle_starttag(self,tag,attrs):
  a=dict(attrs)
  if tag=='a':
   self.links.append(a['href'])
   if a.get('class')=='hold':self.gold.append(Path(a['href']).stem)
  ok(tag not in ['script','iframe','form','object'])
def run():
 p=Index();p.feed((D/'Open.html').read_text());p.close()
 links=p.links[:]
 for name in ['CHECKS.md','README.md']:links+=re.findall(r'\]\(([^)]+)\)',(D/name).read_text())
 for link in links:
  path=(D/link.split('#')[0]).resolve()
  ok(path.is_relative_to(H) and path.is_file(),link)
 ok(set(p.gold)==set(K))
 ok([Path(x).stem for x in p.links if x.startswith('run01/trim/')]==W+L)
 ok([int(x.split('=')[-1]) for x in p.links if '#page=' in x]==list(range(1,31,2)))
 a=read(D/'run01/index.json');s=read(D/'press01/sheets.json')
 report=read(D/'verified01.json')
 ok(s['pdf']==report['pdf']==sha(D/'press01'/PROOF)==sha(D/'press02'/PROOF))
 ok(s['index']==sha(D/'run01/index.json')==sha(D/'run02/index.json')==read(D/'contents.json')['index'])
 ok(len(set(x['pixels'] for x in a.values()))==122)
 with (D/'cards.csv').open() as f:rows0=list(csv.DictReader(f))
 for r,k in zip(rows0,W+L,strict=True):
  n=int(r['Front page'])-1;slot=int(r['Front slot'])-1;rev=int(r['Back slot'])-1
  ok(s['pages'][n][slot]['card']==k==s['pages'][n+1][rev]['card']==r['Key'])
  ok(s['pages'][n+1][rev]['tile']==r['Back']==k[0]+'000')
  ok(sha(D/('run01/trim/'+k+'.png'))==r['Trim SHA-256']==a[k]['image'])
  if k in L:ok(r['Trim SHA-256']==inventory[k]['proof_sha256'])
 ok(len(read(D/'negative-checks.json'))==26)
 ok(report['guide']['guide']==sha(G/'first'/GUIDE))
 print(len(p.links),'local index targets,',len(links),'total links, 120 paired rows and 30 pinned Lot trims checked')
if __name__=='__main__':run()
