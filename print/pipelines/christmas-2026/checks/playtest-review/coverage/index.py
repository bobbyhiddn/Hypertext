"""Make an offline index for the operator. No transcript, tracking or services."""
from pathlib import Path
from html import escape as esc
import re,csv
from html.parser import HTMLParser
D=Path(__file__).resolve().parent
def read(name):
    with (D/name).open(newline='',encoding='utf-8-sig') as f:
        return list(csv.reader(f))[1:]
def link(target,caption):
    return '<a href="#'+target+'">'+esc(caption)+'</a>'
def refs(ids):
    if ids=='Context': return 'Context only'
    return ' '.join(link(id,id) for id in ids.split())
items=read('Hypertext-Findings.csv')
periods=read('Source-index.csv')
claims=read('Summary-check.csv')
from anchors import extra
parts=['''<!doctype html><html lang="en"><meta charset="utf-8">
<meta name="viewport" content="width=device-width,initial-scale=1">
<title>Hypertext · September playtest index</title>
<style>
*{box-sizing:border-box}body{margin:auto;max-width:48rem;padding:1.3em;background:#fcfbf7;color:#192e49;font:1.09rem/1.5 Georgia,serif}
h1,h2,h3{line-height:1.14;text-wrap:balance}h1{font-size:2.18em;margin:.42em 0}h2{font-size:1.52em;padding-top:.48em}
section{margin-top:2em}p{margin:.5em 0}article{border-top:1px solid #9eb2b5;padding:1em 0;break-inside:avoid}
h3{font-size:1.15em;margin:.45em 0}a{color:#115d54;text-underline-offset:.16em}
header,small,nav,footer,.ev,.idx{font: .87em/1.55 system-ui,sans-serif}small,header{color:#784915;font-weight:600}
.ev{color:#435867}nav a,.idx a,.ev a{display:inline-block;padding:.28em .52em .28em 0}
aside{background:#e9f3ef;border-left:3px solid #1c6756;padding:.55em .85em;margin:.6em 0}
:target{outline:2px solid #916329;outline-offset:4px;scroll-margin:12px}
.idx{display:grid;grid-template-columns:8em 1fr;gap:.6em;padding:.65em 0;border-top:1px solid #bcc9c8}
footer{padding-top:1em} @media(max-width:31rem){body{padding:1em}.idx{display:block}h1{font-size:1.85em}}
@media print{body{font-size:10pt}nav,footer{display:none}a{color:inherit;text-decoration:none}.idx,aside{break-inside:avoid}}
</style>
<body id="start"><header>H Y P E R T E X T &nbsp; / &nbsp; BABEL ALPHA &nbsp; • &nbsp; 12 DEC 2026</header>
<h1>What the table told us</h1>
<p>September 12 gave us 28 findings. Your December request to preserve the original lettering and enlarge the play text is F05, the 29th item in the review.</p>
<aside><b>Keep the Christmas rules for the next test.</b> Deal seven, keep the reveal plus one on a pass, discard at End if able and score each Wreath at two. Observe one Chapter before teaching the examples.</aside>
<p>Reading a private hand, closing the loaded box and playing without coaching still need people at a table. The digital tiebreak still differs from the printed rule.</p>
<nav aria-label="Sections">''']
groups={1:'Print and reading',6:'Learning a turn',16:'Card readings',23:'Pace and scoring'}
parts.extend(link('g'+str(n),label) for n,label in groups.items())
parts.append(link('claims','Generated summary')+link('index','Recording index')+'</nav>')
parts.append('<p class="ev">Select an entry range to see the related passage. Each passage links back to the findings. Panel numbers refer to the first folding proof. They point to teaching material, without certifying it.</p>')
for i,(id,area,obs,cited,ranges,decision,proof,panels,test) in enumerate(items,1):
    if i in groups:
        parts.append(f'<h2 id="g{i}">{groups[i]}</h2>')
    decision=decision.replace('Open under 046. ', 'The layout is still under review. ')
    source=' '.join(link('e'+r.split('–')[0],r) for r in ranges.split(', ')) if i!=5 else esc(ranges)
    parts.append(f'''<article id="{id}"><small>{id} &nbsp; / &nbsp; {esc(area)}</small>
<h3>{esc(obs)}</h3><p>{esc(decision)}</p>{extra(id,periods,link)}<aside><b>Next check</b> &nbsp;{esc(test)}</aside>
<div class="ev">{esc(proof)} &nbsp; · &nbsp; {esc(panels)}<br>{esc(cited)}<br>Source &nbsp; {source}</div>
<footer>{link('start','Back to sections')}</footer></article>''')
parts.append('<h2 id="claims">What the generated summary got right and wrong</h2><p>Check the summary against play. Its four suggested actions are listed separately at the end. An idea to print another set is still a proposal.</p>')
for topic,ids,result in claims:
    parts.append(f'<div class="idx"><strong>{esc(topic)}</strong><div>{esc(result)}<br>{refs(ids)}</div></div>')
parts.append('''<h2 id="index">Recording index</h2>
<p>The two identical lines within each timestamp were counted once. Separate remarks in the same second keep separate entry numbers. These 137 passages cover all 2,117 entries through 1:02:45. Times use elapsed minutes and seconds.</p>
<p>Each cue describes the play in a passage. It may include pauses or side conversations. Private chatter stays out. Context-only passages add no gameplay claim. The links show what was reviewed. They cannot establish who held a card or what happened off mic.</p>''')
for a,b,lo,hi,ids,note in periods:
    parts.append(f'<div class="idx" id="e{a}"><div>{lo}–{hi}<br><b>#{a}–{b}</b></div><div>{esc(note)}<br>{refs(ids)}</div></div>')
parts.append('<footer>'+link('start','Back to sections')+'</footer></body></html>')
page='\n'.join(parts)
class Check(HTMLParser):
    def __init__(self):
        super().__init__()
        self.ids=set()
        self.links=set()
    def handle_starttag(self,tag,attrs):
        a=dict(attrs)
        assert tag not in ('script','iframe','img','form','object','embed')
        if 'id' in a:
            assert a['id'] not in self.ids
            self.ids.add(a['id'])
        if 'href' in a:
            assert a['href'].startswith('#')
            self.links.add(a['href'][1:])
c=Check()
c.feed(page)
assert c.links<=c.ids and len(items)==29 and len(periods)==137 and len(claims)==15
assert all(('F%02d'%i in c.links) for i in range(1,30) if i!=5)
assert all('e'+a in c.links for a,b,lo,hi,ids,note in periods if ids!='Context')
assert not any(s in page for s in ['[EN>EN]', '/home/', 'http://', 'https://','<pasted-text>'])
(D/'Hypertext-Playtest-Index.html').write_text(page)
print('Checked',len(c.links),'distinct internal destinations.')
