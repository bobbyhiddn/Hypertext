from tower import *
from html import escape
def page(pack,ledger):
 css="""
 *{box-sizing:border-box}body{margin:0;background:#f5efdf;color:#11233b;font:18px/1.55 Georgia,serif}
 a{color:#0c5145;text-decoration-thickness:1px;text-underline-offset:.16em}
 main,.hero{max-width:1030px;padding:30px 5%;margin:auto}
 header{background:#0d2037;color:#fff5db;border-bottom:6px solid #bc9255}
 .hero{display:grid;grid-template-columns:1fr 175px;align-items:center;gap:32px}
 .mark,h3,nav,small,.pill,.tag,summary{font:600 .84rem/1.55 system-ui,sans-serif;letter-spacing:.055em}
 .mark{color:#edcb94;letter-spacing:.18em}
 h1{font-size:clamp(2rem,6vw,4.3rem);letter-spacing:-.04em;font-weight:normal;margin:.15em 0;line-height:1.08}
 h2{font-size:1.72rem;line-height:1.2;color:#11233b;margin:1.1em 0 .55em}
 header p{margin:.4em 0 1em;font-size:1.1rem}img{max-width:100%;height:auto;display:block}
 header img{height:223px;width:auto;box-shadow:0 6px 24px #0009;transform:rotate(3deg)}
 nav{display:flex;flex-wrap:wrap;gap:8px 18px;margin-top:22px}nav a{color:#ffdfa7}
 .verify{background:#fbf6e9;border-left:4px solid #a26031;padding:14px 20px;margin-bottom:24px}
 .verify p{margin:.5em 0} .tag{color:#82431d}
 .folders{display:grid;grid-template-columns:repeat(2,1fr);gap:8px}
 .folders a{background:#143c39;color:#fff7dd;text-decoration:none;padding:12px 18px}
 .folders a:hover{background:#11233b}section{margin-bottom:2.6em}
 h3{color:#914c19;margin-bottom:.65em}p{margin:.55em 0}
 details{margin:8px 0;background:#fffaf0;border:1px solid #d3c6ac}
 summary{padding:12px 16px;cursor:pointer}
 .row{display:flex;gap:12px;padding:6px 14px;border-top:1px solid #dfd3bf;font-size:15px;align-items:center}
 .row span{flex:1} .row input{width:18px;height:18px;accent-color:#155143}
 .row:has(input:checked){background:#d9e9db}
 footer{padding:20px 0;font-size:.9em;border-top:1px solid #ac8d5d}
 @media(max-width:630px){.hero{grid-template-columns:1fr 23%;gap:10px}header img{height:auto}
 .folders{grid-template-columns:1fr} .row{font-size:14px;gap:7px}.mark{font-size:.67rem}}
 @media print{.hero{color:#152438}section{break-inside:avoid}.folders a{color:#17352e}}
 """
 s="""<!doctype html><html lang=en><meta charset=utf-8><meta name=viewport content="width=device-width,initial-scale=1">
 <title>Hypertext · Towerfall | One private set</title><style>"""+css+"""</style>
 <header><div class=hero><div><div class=mark>HYPERTEXT &nbsp; / &nbsp; TOWERFALL</div>
 <h1>One private set</h1><p>120 cards &nbsp; · &nbsp; 2 guides &nbsp; · &nbsp; 46 Letters &nbsp; · &nbsp; 2 Wreaths</p>
 <nav><a href="ORDER.txt">Order instructions</a><a href="Inventory.csv">Print inventory</a>
 <a href="Letters.csv">Coin pairings</a></nav></div>
 <img alt="Word back in navy and gold" src="Upload/Words/Parchment-Word-Back.png"></div></header>
 <main><div class=verify><span class=tag>BEFORE APPROVAL</span>
 <p>The original Lot headers and footer cross the printer’s safety line. Review the <a href="Proofs/Hypertext-Packing.pdf#page=4">marked example</a> and every vendor proof.</p>
 <p>Use the blue Word artwork on the lid, base and tarot insert. The punchout boards are wider than the tray. Allow for separate packing. Check that both guides and all pieces fit after punching.</p></div>
 <section><div class=folders>
 <a href="Proofs/Hypertext-Reader.pdf">Read the rules</a>
 <a href="Proofs/Hypertext-Packing.pdf">Check the box and packing plan</a>
 <a href="Proofs/Hypertext-Fold-Test.pdf">Fold the guides · US Legal</a>
 <a href="Proofs/Hypertext-Cut-Test.pdf">Check the pieces · US Letter</a></div></section>
 <section><h2>Check the artwork</h2>
 <a href="Proofs/Hypertext-Comparison.jpg"><img src="Proofs/Hypertext-Comparison.jpg" alt="Word and Lot backs, packaging and both sides of the folded guides"></a>
 <a href="Proofs/Hypertext-Pieces.jpg"><img src="Proofs/Hypertext-Pieces.jpg" alt="All 46 letters with their reverse sides, both rings and the starter disc"></a></section>
 <h2>Upload checklist</h2>
 <div class=verify><span class=tag>TWO MEDIUM CIRCLE CHIT SETS</span>
 <p><b>Hebrew Letters</b> · H01–H22 · 22 coins<br>
 <b>Greek Letters</b> · G01–G24 · 24 coins</p>
 <p>Use one set per alphabet and one copy per letter. Choose Component for Back From. Reopen each set and check every face and back by code. The two Wreaths share a separate Bullseye.</p></div>
 <p>Open <a href="ORDER.txt">the instructions</a> first. Upload only the PNGs in <b>Upload</b>. Keep already staged decks. Each line below represents one component or one common deck back. Checkmarks last until you reload this page.</p>"""
 for group in dict.fromkeys(q[0] for q in ledger):
  selected=[q for q in ledger if q[0]==group]
  s+='<details><summary>'+escape(group)+' &nbsp;·&nbsp; '+str(len(selected))+'</summary>'
  for q in selected:
   s+='<div class=row><input type=checkbox aria-label="Checked '+escape(q[1])+'"><span>'+escape(q[1])+'</span>'
   for txt,ref in zip(q[2:4],q[4:6]):
    if ref:s+='<a href="'+escape(ref)+'">'+escape(txt)+'</a>'
   s+='</div>'
  s+='</details>'
 s+='<footer>One copy of each item. Use the single Bullseye image on both sides. Upload the folio backs as supplied. These print files still need vendor proof approval and a physical check.</footer></main></html>'
 (pack/'START-HERE.html').write_text(s)

