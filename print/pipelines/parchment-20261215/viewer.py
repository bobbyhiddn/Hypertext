"""Keep the offline viewer local. Only deliberate clicks open the printer's pages."""
from pack import *
s=(BASE/'start.tpl').read_text()
s=s[:s.index('<p class="kicker">')].replace('HX01-','Parchment-').replace('Parallel 01','Parchment')
s=s.replace('--gold:#976424','--gold:#815021')
s=s.replace('</style>','.caution{background:#f6ead1;border-left:4px solid #995024;padding:15px;margin:18px 0 0}.caution strong{color:#73341d}#stage{isolation:isolate}</style>')
s+="""
<p class="kicker">Christmas 2026 &nbsp; / &nbsp; Private proof</p>
<h1>Gold parchment</h1>
<p>Check the Words against MIGHTY, SCATTER, PELEG and SPEAK. The ability sits on the left in its original lettering at 120%. Longer verses and language pairs have more room on the right where needed. All 30 Lots and their back are the original files.</p>
<div class="caution"><strong>Check the Lot edges before ordering.</strong> Select REMNANT or CREATION and turn on the guides. The LOT and CARD COUNT labels and the series footer extend beyond the blue safety line. A shifted cut can clip them or leave uneven borders. If that risk is unacceptable, hold the order. The printer’s own proof shows the final guides.</div>
<section><h2><b>01</b> Read one sheet</h2>
<p>Print on landscape US Letter at 100% with page fitting off. The two outside ticks should measure exactly two inches. Check FLOOD’s eight references, BROTHER’s three dots, SPEAK’s last two citations and both Lot edges in normal table light.</p>
<div class="actions"><a class="primary" href="Print-at-home/Check-one-sheet.pdf">Open the size check</a><a href="ORDER.txt">Order checklist</a></div>
<p>Use the full PNG link to inspect individual details. Decide on the Word design before uploading any files. This preview keeps the study panels from December 13 intact on the four reference Words.</p></section>
<section><h2><b>02</b> Set up two Poker Decks</h2>
<p>For one family set, start a new private game at <a href="https://www.thegamecrafter.com/">The Game Crafter</a>. Under Make → Cards, add two standard Poker Decks. Use the exact folders below.</p>
"""
suffix=(BASE/'end.tpl').read_text()
s+=suffix[suffix.index('@@DECKS@@'):]
s=s.replace('Hypertext-Folding-Guide-03.pdf','Hypertext-Folding-Guide.pdf')
s=s.replace('Check the headers, footer, language marks and correct back.', 'Check each back, header, footer and language mark. Pay special attention to the original Lot edges.')
s=s.replace('Stop on any clipped or missing content.', 'Stop if any text is clipped or the print risk is unacceptable.')
s=s.replace('Use <strong>Add To Cart</strong>', 'After reviewing the proofs, use <strong>Add To Cart</strong>')
s=s.replace('If timing is tight, use the duplex home copy.', 'The separate home PDF is a backup if transit takes too long.')
assert not any(t in s for t in ['Parallel','HX01','127.0.0.1','workbench','F20'])
template=(BASE/'start.py').read_text()
template=template[:template.index('s=(D/')]+'s=page\n'+template[template.index("for k,v in [('OPTIONS'"):]
exec(template,dict(page=s))
v=(BASE/'viewer-test.cjs').read_text().replace('Parallel-01/','Parchment/').replace('HX01-','Parchment-')
(D/'viewer-test.cjs').write_text(v)
