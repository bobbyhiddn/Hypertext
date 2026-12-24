"""Create a standalone local index with current page links, exact trims and a review register."""
from press import *
from html import escape
def flags(k,z):
 notes=[]
 if k in K:notes.append('Reflowed study')
 if k in L:notes.append('Provisional Lot')
 if k in ('w011','w019','w020','w028'):notes.append('Matching letters from the same edition')
 elif z.get('contacts'):notes.append('Original letter contact')
 if k in ['w004','w008']:notes.append('Original descenders clear the lower rule')
 if k in ('w023','w014','w057'):notes.append('Touching verse letters separated')
 if k in ('l006','l024','l028'):notes.append('Two-pixel clearance')
 more={'w004':'Pages and CONTEXT in bold','w065':'Chapter Lot in title case','w015':'COMPLEXITY in regular capitals','w008':'Repeated they excluded to match the record','w013':'Inspect the bottom rule','w052':'Check the dot on the i','w090':'All eight references retained','w021':'Ellipsis moved with its complete line','l019':'Fourth join uses the first plus','l027':'Pale fifth base and one-pixel brace clearance'}
 if k in more:notes.append(more[k])
 return notes
HEAD="""<!doctype html><html lang="en"><meta charset="utf-8"><meta name="viewport" content="width=device-width,initial-scale=1">
<title>Hypertext · Christmas proof 03</title>
<style>
*{box-sizing:border-box}body{margin:0;background:#f7f0de;color:#183239;font:17px/1.48 system-ui,sans-serif}
main,header>div{max-width:68rem;margin:auto;padding:2rem 5%}header{background:#132b33;color:#fff6dd;border-bottom:4px solid #c39657}
h1,h2{font-family:Georgia,serif;font-weight:normal}h1{font-size:clamp(2.5rem,6vw,4.4rem);line-height:1.1;margin:.65rem 0}h2{font-size:2rem;margin:.8rem 0}
header b,header a{color:#efc985}header b{font-size:.8rem;letter-spacing:.12em}
a{color:#045f5d;text-underline-offset:.18em}a:focus-visible{outline:3px solid #cc8131}
p{max-width:47rem;margin:.8rem 0}nav{display:flex;gap:1.5rem;flex-wrap:wrap}
section{margin:2rem 0;border-top:1px solid #b89764}section h3{display:flex;justify-content:space-between;align-items:center}
.grid{display:grid;gap:.65rem;grid-template-columns:repeat(4,minmax(0,1fr))}
.grid a{display:block;color:#1d4544;border:1px solid #dcc7a2;background:#fffbef;padding:.65rem;text-decoration:none;border-radius:4px}
.grid b{display:block;font-size:.8rem;color:#8b5d27;letter-spacing:.04em}
.grid a:hover{background:#fff;box-shadow:0 1px 4px #b19968}
.grid a.hold{border-left:4px solid #ac742a}img{width:100%;height:auto;display:block}
.compare{max-width:53rem;display:block;border:1px solid #9c7b46;margin:1rem 0}
@media(max-width:710px){.grid{grid-template-columns:1fr 1fr}nav{gap:.9rem}main{padding-top:.8rem}}
</style>
<header><div><b>HYPERTEXT &nbsp; / &nbsp; CHRISTMAS 2026 &nbsp; / &nbsp; PRIVATE PROOF 03</b>
<h1>One layout for every Word</h1>
<p>The gold ticks mark the same divider on each card. The small step gives long ability phrases room while both verses stay on the right.</p>
<nav><a href="@PDF">Full deck · 30 pages</a><a href="@GUIDE">Folding guide · 4 pages</a><a href="cards.csv">Sheet map</a></nav>
</div></header><main>
<h2>Check the columns</h2>
<p>Open the comparison for the six full-resolution trims. The original emphasis stays in place. Inspect the joins on NAKED, MULTIPLY and DISCORD, and read the small marks on FLOOD.</p>
<a class="compare" href="Hypertext-03-Comparison.png"><img src="Hypertext-03-Comparison.png" alt="Mighty, Ark and Naked above Scatter, Speak and Peleg at the same size"></a>
<p>The four cards marked in gold were rebuilt from the studies. The closest gaps between their verses, from the Christmas original to proof 03, are measured at 300 ppi.</p>
<ul>@GAPS</ul>
<p><strong>Print approval is on hold.</strong> The 30 Lots remain provisional. Paper reading, one uncoached Chapter and closure with the loaded deck and guide still need a physical check.</p>
<nav><a href="README.md">Reading notes</a><a href="divider-review.csv">All 90 Words</a><a href="CHECKS.md">Checks</a></nav>
<h2>Find a card</h2><p>Choose a sheet to open its front page in the deck PDF. Choose a name to open the full trim.</p>"""
def build():
 content={z['k']:z for z in read(D/'contents.json')['records']}
 source=read(D/'run01/index.json')
 report=read(D/'verified01.json')
 check=sha(D/'press01'/PROOF)
 ok(report['pdf']==check and report['guide']['guide']==sha(G/'first'/GUIDE))
 with (D/'run01-measures.csv').open() as f:gaprows=list(csv.reader(f))[1:]
 table=[];data=[];terms=[]
 for n,k in enumerate(W+L):
  z=content[k];entry=source[k]
  sheet=n//8+1
  notes=flags(k,z)
  if n%8==0:
   table.append(f'<section><h3><a href="press01/{PROOF}#page={2*sheet-1}">Sheet {sheet:02}</a> <small>Pages {2*sheet-1}–{2*sheet}</small></h3><div class="grid">')
  title=escape(entry['label'].title())
  detail=escape(' · '.join(notes))
  badge=' class="hold"' if k in K else ''
  table.append(f'<a{badge} href="run01/trim/{k}.png" title="{detail or title}"><b>{k.upper()}</b> {title}</a>')
  if n%8==7:table.append('</div></section>')
  data.append([sheet,2*sheet-1,1+n%8,k,entry['label'],k[0]+'000',1+4*((n%8)//4)+(3-n%4),z.get('facts',0),z.get('slots',0),z.get('joins',0),' / '.join(notes),entry['image']])
  if k in W:
   a=read(D/('run01/checks/'+k+'.json'))
   for j,row in enumerate(a['ability'][1:],1):
    for t in row:
     if any(s[:1].isupper() for s in t['word'].split()):
      terms.append([entry['label'],sheet,j,t['word'],t['mask'],' '.join(map(str,t['original']))])
 def save(name,h,rows):
  with (D/name).open('w',newline='') as f:
   w0=csv.writer(f);w0.writerow(h);w0.writerows(rows)
 save('cards.csv',['Sheet','Front page','Front slot','Key','Card','Back','Back slot','Facts','Lot slots','Joins','Review','Trim SHA-256'],data)
 save('emphasis.csv',['Card','Sheet','Ability line','Exact capitalized run','Ink SHA-256','Source bounds'],terms)
 metrics=[]
 for k in ('w003','w004','w015','w065'):
  z=next(r for r in gaprows if r[0]==k and r[2:4]==['print','Verse blocks'])
  metrics.append(f'<li><b>{escape(z[1].title())}</b> &nbsp;{z[4]} → {z[5]} px</li>')
 page=HEAD.replace('@PDF','press01/'+PROOF).replace('@GUIDE','../illustrated/fold-03/first/'+GUIDE).replace('@GAPS',''.join(metrics))
 (D/'Open.html').write_text(page+''.join(table)+'</main></body></html>\n')
if __name__=='__main__':build()
