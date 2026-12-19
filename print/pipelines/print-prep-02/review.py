"""A local, read-only sheet index. There is one PDF and one set of images."""
from press import *
from html import escape
def flags(k,z):
 notes=[]
 if k in K:notes.append('Retained study with tighter learning gaps')
 if z.get('band'):notes.append(('Old' if z['band']==1 else 'New')+' Testament verse spans the card')
 if k in L:notes.append('Provisional Lot')
 if k in ('w011','w019','w020','w028'):notes.append('Matching letters from the same edition')
 elif z.get('contacts'):notes.append('Same-card letter contact')
 if k in ['w004','w008']:notes.append('Original descenders protected at the lower rule')
 if k in ('l006','l024','l028'):notes.append('Two-pixel clearance')
 more={'w004':'Pages and CONTEXT in bold','w065':'Chapter Lot in title case','w015':'COMPLEXITY in capitals, regular weight','w008':'Repeated they removed to match the record','w013':'Verify the bottom rule','w052':'Check the dot on the i','w090':'All eight references retained','w021':'Ellipsis moved with its complete line','l019':'Missing join restored from first plus','l027':'Light fifth base and one-pixel clearance at brace'}
 if k in more:notes.append(more[k])
 return notes
def build():
 content={z['k']:z for z in read(D/'contents.json')['records']}
 source=read(D/'run01/index.json')
 report=read(D/'verified01.json')
 check=sha(D/'press01'/PROOF)
 ok(report['pdf']==check and report['guide']['guide']==sha(G/'first'/GUIDE))
 with (D/'clearance-review.csv').open() as f:gaprows=list(csv.reader(f))[1:]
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
HEAD="""<!doctype html><html lang="en"><meta charset="utf-8">
<meta name="viewport" content="width=device-width, initial-scale=1"><title>Hypertext · Christmas proof</title>
<style>
*{box-sizing:border-box}body{background:#faf6ed;color:#1a3042;margin:0;font:16px/1.55 system-ui,sans-serif}
header{background:#162e3d;color:#fffcf4;padding:2.2rem 0}main,.inner{width:min(94%,970px);margin:auto}h1,h2,h3{font-family:Georgia,serif;font-weight:500;line-height:1.18}h1{font-size:clamp(2.35rem,6vw,4.2rem);margin:.5rem 0 1rem}
h2{font-size:1.9rem;margin:1.6em 0 .6em}h3{font-size:1.4rem;margin:.7em 0}
p{max-width:74ch}small,.kicker{letter-spacing:.09em;font:600 .77rem system-ui,sans-serif}small{margin-left:1em;color:#516376}.kicker{color:#f5cb85}
a{color:#005d56;text-underline-offset:.18em}header a{display:inline-block;background:#f7cd87;color:#182f40;padding:.65rem 1.1rem;font-weight:650;margin:.5rem .55rem 0 0;border-radius:.2rem;text-decoration:none}
header a+a{color:white;background:transparent;outline:1px solid #a9c8ca}a:hover,a:focus-visible{outline:3px solid #bf862d}
section{padding:.25rem 0 1rem;border-top:1px solid #d7c6a9}.grid,ul{display:grid;grid-template-columns:repeat(4,minmax(0,1fr));gap:.4rem}
.grid a{display:block;padding:.55em;text-decoration:none;background:#fffdf9;border:1px solid #e6dcca;font-size:.94rem}
.grid b{font:small monospace;color:#5b6770}ul{list-style:none;padding:0}ul li,.grid .hold{background:#f7e5bb;color:#583917;padding:.55em}
main{padding-bottom:3rem}@media(max-width:760px){.grid,ul{grid-template-columns:1fr 1fr}}@media(max-width:405px){.grid a{font-size:.87rem;padding:.55em .3em}.grid b{display:block}}
</style><body><header><div class="inner"><div class="kicker">HYPERTEXT &nbsp; / &nbsp; CHRISTMAS 2026 &nbsp; / &nbsp; PRIVATE PROOF 02</div>
<h1>Paired languages</h1><p>90 Words and 30 Lots on 15 double-sided Letter sheets. The ability lettering is 20% larger. The learning text keeps its original size.</p>
<a href="@PDF">Open deck · 204 MB</a><a href="@GUIDE">Open folding guide</a></div></header>
<main><h2>Four cards need a spacing review</h2>
<p>The gold entries match the earlier samples exactly. The gap between the verse blocks is smaller on each one. These measurements compare the bounds of the original and revised lettering on the 300 ppi trim.</p>
<ul>@GAPS</ul><p>On SPEAK, the Hebrew heading also sits closer to the letters. The gap between their boxes went from 8 to 4 pixels. The closest dark strokes leave 5 pixels. <a href="clearance-review.csv">See all measurements</a>.</p>
<h2>Using this proof</h2>
<p>Use landscape Letter at 100% and flip on the short edge. Check the two-inch line on both sides. Cut on the front ticks to 2½ × 3½ inches. The backs switch on sheet 12. The Lots are provisional.</p>
<p>Keep the order on hold for the spacing review, a private read in ordinary light, one Chapter without coaching and a box check with the entire set and both folded sheets. <a href="README.md">Read the notes</a> or <a href="cards.csv">open the card checklist</a>.</p>
<h2>Find a card</h2><p>Choose a sheet for the PDF or a name for the trim image. Your screen may resize the image.</p>
"""
if __name__=='__main__':build()
