from pathlib import Path
import html,json,re,markdown,yaml
from hypertext.lots.rules import load_lot_rules
from html.parser import HTMLParser
D=Path(__file__).resolve().parent
root=Path("series/2026-Q1")
e=html.escape
raw=Path("docs/rules.md").read_text()
md=markdown.Markdown(extensions=["tables","toc","sane_lists"])
book=md.convert(raw).replace('<table>', '<div class="scroll"><table>').replace('</table>','</table></div>')
book=book.replace('<h1 ', '<h2 ').replace('</h1>', '</h2>')
jumps=''.join(f'<a href="#{r["id"]}">{e(r["name"])}</a>' for r in md.toc_tokens[0]['children'])
lotItems=[]
for p in load_lot_rules():
    letters=f'{p["visitor_letters"]}/{p["owner_letters"]}'
    lotItems.append(f"""<article id="lot-{p['id']:02}">
<small>LOT {p['id']:02} · {p['cards']} CARDS</small>
<h3>{e(p['name'].title())}</h3><p>{e(p['display'])}</p>
<aside>{p['chapter_value']} points per Page · {letters} Letters for visitor/owner</aside></article>""")
words=[]
for src in sorted((root/'cards').glob('*/card.json')):
    v=json.loads(src.read_text())['content']
    cost={'COMMON':0,'UNCOMMON':0,'RARE':1,'GLORIOUS':2}[v['RARITY_TEXT']]
    words.append(f"""<article id="word-{v['NUMBER']}">
<small>#{v['NUMBER']} · {e(v['CARD_TYPE'])} · {e(v['RARITY_TEXT'])}</small>
<h3>{e(v['WORD'].title())}</h3><p>{e(v['ABILITY_TEXT'])}</p>
<aside>Discard {cost} to activate · Held cost {cost+1}<br> Lore {v['STAT_LORE']} &nbsp; / &nbsp; Context {v['STAT_CONTEXT']} &nbsp; / &nbsp; Complexity {v['STAT_COMPLEXITY']}</aside></article>""")
assert len(lotItems)==30 and len(words)==90
page="""<!doctype html><html lang="en"><meta charset="utf-8">
<meta name="viewport" content="width=device-width,initial-scale=1">
<title>Hypertext · Babel Alpha · Table reference</title>
<style>
*{box-sizing:border-box}body{margin:0;color:#192845;background:#f8f6ef;font:17px/1.52 system-ui,sans-serif}header{background:#192845;color:#fff;padding:1.6rem 5vw}header small{color:#efcd85}
nav{position:sticky;top:0;background:#192845;display:flex;justify-content:center;gap:1.5rem;padding:.8rem;color:white;font-weight:650}
nav a{text-decoration:none;color:#fff}nav a:focus,nav a:hover{text-decoration:underline}main,header div{max-width:960px;margin:auto}main{padding:1.2rem}
h1,h2,h3{font-family:Georgia,serif;margin:.5rem 0;line-height:1.12}h1{font-size:clamp(2.1rem,7vw,3.3rem)}h2{font-size:1.8rem;margin-top:2rem}
h3{font-size:1.35rem}p{margin:.7rem 0}small,aside{color:#175c50;font-size:.84rem;font-weight:600}small{letter-spacing:.075em}
article{padding:1.2rem;background:white;border:1px solid #dedbce;border-top:3px solid #a77731;border-radius:6px;overflow-wrap:anywhere}
[hidden]{display:none!important}.grid{display:grid;gap:.8rem;grid-template-columns:repeat(auto-fit,minmax(min(100%,330px),1fr))}article p{font-size:1.1rem}
input{width:100%;padding:.9rem;border:1px solid #748587;border-radius:6px;font:inherit;background:white;margin:.4rem 0}
output{color:#175c50;font-size:.95rem}.toc{display:flex;flex-wrap:wrap;gap:.48rem}.toc a{color:#175c50;background:white;padding:.35rem .6rem;border-radius:.3rem}
:target{scroll-margin-top:4rem}.scroll{overflow:auto}table{border-collapse:collapse;background:white;font-size:.95rem}
td,th{border:1px solid #c8c9c4;padding:.4rem .6rem;text-align:left}th{background:#e3efea}
section{overflow-wrap:anywhere}blockquote{border-left:4px solid #a77731;padding:0 1rem;margin:1rem 0}hr{border:0;border-top:1px solid #ceccc4;margin:1.6rem 0}
@media print{nav,form{display:none}article,table{break-inside:avoid}body{background:white;font-size:11pt}}
</style><body><header><div><small>H Y P E R T E X T &nbsp; / &nbsp; BABEL ALPHA</small><h1>At the table</h1>Christmas playtest · 12 December 2026</div></header>
<nav><a href="#find">Find</a><a href="#lots-index">Lots</a><a href="#words-index">Words</a><a href="#book">Rules</a></nav><main>
<div id="find"><label for="q"><strong>Find a Word or Lot</strong></label>
<input type="search" id="q" placeholder="Try Grace, 027, NAME or Tower" autocomplete="off">
<output id="count" for="q" aria-live="polite">120 cards</output></div>
<section id="lots-index"><h2>Lots</h2><p>The middle Lot makes Pages. Any player’s Portion earns Letters. ADJ means Adjective.</p><div class="grid">""" + ''.join(lotItems)+"""</div></section>
<section id="words-index"><h2>Words</h2><p>Each activation from hand also costs one Letter. Pay the printed discard cost with other hand cards.</p><div class="grid">""" + ''.join(words)+"""</div></section>
<section id="book"><h2>Rulebook index</h2><div class="toc">"""+jumps+'</div>'+book+"""</section></main>
<script>
const q=document.getElementById("q"), all=[...document.querySelectorAll("article")];
function filterCards(){
 const words=q.value.toLowerCase().trim().split(/\\s+/);
 let found=0;
 for(const a of all){
  const content=a.textContent.toLowerCase();
  a.hidden=!words.every(w=>content.includes(w));
  if(!a.hidden) found++;
 }
 document.getElementById("count").textContent=found===0?"No matches. Clear the search to see every card.":found+" of 120 cards";
 for(const s of document.querySelectorAll("section[id$='-index']"))s.hidden=!s.querySelector("article:not([hidden])");
}
q.addEventListener("input",filterCards);
document.querySelectorAll('nav a').forEach(a=>a.addEventListener('click',()=>{q.value='';filterCards()}));
filterCards();
</script></body></html>"""
links=re.findall('href="#([^"]+)"',page)
ids=re.findall(' id="([^"]+)"',page)
assert len(links)>20 and not set(links)-set(ids)
assert len(set(ids))==len(ids)
assert page.count('<article id=')==120 and 'Use the usual Record limits.' in page
(D.parent/'Hypertext-Reference.html').write_text(page)
print(len(page),'characters,',len(links),'local anchors, 120 cards and rules')
