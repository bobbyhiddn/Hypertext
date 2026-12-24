from source import *
from base64 import b64encode
import zlib
s=base/'site'
plan=json.loads((out/'plan.json').read_text())
assert len(plan)==120
def item(z):return [z['reason'],z['measures'],[[round(v,4) for v in op] for op in z['op']],z['need'],round(z['space'],2)]
payload={k:[item(v['15']),item(v['20'])] for k,v in plan.items()}
packed=b64encode(zlib.compress(json.dumps(payload,separators=(',',':')).encode(),9))
(s/'placement.js').write_bytes(b"const packed='"+packed+b"';\n")
atlas=Image.new('RGB',(596*6,82*15))
for i in range(90):
 im=get(f'w{i+1:03d}')
 atlas.paste(im.crop((82,448,678,530)),(i%6*596,i//6*82))
atlas.save(s/'letters.avif',quality=38,speed=6,max_threads=3)
for fn in ('index.html','prints.html'):
 html=(base/'restored/site'/fn).read_text()
 html=html.replace('<button class="notesButton', '''<a class="trialLink" href="lettering.html#w003">Lettering<span> study</span></a>
  <button class="notesButton''')
 html=html.replace('</head>','''<style>
 .trialLink{margin-left:auto;color:var(--gold);font-size:14px;padding:9px 12px;text-underline-offset:4px}
 .mast .notesButton{margin-left:0}
 @media(max-width:600px){.trialLink{font-size:13px;padding:8px}.trialLink span{display:none}}
 @media(max-width:440px){.mast .notesButton span{display:none}.mast .notesButton{width:37px;min-height:40px}.mast{padding:0 10px}}
</style>
<script defer src="history-link.js"></script>
</head>''').replace('id="openInfo"','id="openInfo" aria-label="Print notes"')
 (s/fn).write_text(html)
(s/'history-link.js').write_text("""function toStudy(){
 const id=location.hash.slice(1)
 document.querySelector('.trialLink').href='lettering.html#'+(/^[wl](?!000)\\d{3}$/.test(id)?id:'w003')
}
window.addEventListener('hashchange',toStudy)
window.addEventListener('load',toStudy)
""")
print('payload',len(packed),'total',sum(p.stat().st_size for p in s.rglob('*') if p.is_file()))
