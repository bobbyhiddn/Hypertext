from pack import *
from html import escape
opts=[];rows=[];decks=[]
for name,group,ink in [('Words',W,'Blue and gold'),('Lots',L,'Green and silver')]:
 back=path(group[0][0]+'000').as_posix()
 opts.append('<optgroup label="'+name+'">')
 for k in group:
  label=f'{k.upper()} · {src[k]["label"].title()}'
  opt=' selected' if k=='w003' else ''
  opts.append(f'<option{opt}>{escape(label)}</option>')
  rows.append(dict(label=label,deck=name,face=path(k).as_posix(),back=back))
 opts.append('</optgroup>')
 links=''.join(f'<a href="{path(g).parent.as_posix()}/">{path(g).parent.name.replace("-","–")}</a>'for g in group[::25])
 decks.append(f'<div class="deck"><a href="{back}"><img src="{back}" alt="{name} back"></a><div><strong>{name} · {len(group)} cards</strong><br><a href="{back}">{ink} back</a><div class="mini">{links}</div></div></div>')
s=(D/'start.tpl').read_text()+(D/'end.tpl').read_text()
for k,v in [('OPTIONS',''.join(opts)),('DECKS',''.join(decks)),('INDEX',json.dumps(rows,ensure_ascii=False))]:
 assert s.count('@@'+k+'@@')==1
 s=s.replace('@@'+k+'@@',v)
assert '@@' not in s
(KIT/'START-HERE.html').write_text(s)
