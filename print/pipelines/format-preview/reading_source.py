from pathlib import Path
import html, json, re
base=Path(__file__).resolve().parent
site=base/'site'
s=(base.parent/'christmas-2026/Hypertext-Reference.html').read_text()
entries=re.findall(r'<article id="(word|lot)-(\d+)">\s*<small>(.*?)</small>\s*<h3>(.*?)</h3><p>(.*?)</p>\s*<aside>(.*?)</aside></article>',s,re.S)
index={c['id']:c['name'] for c,_,_ in json.loads((base/'paired.json').read_text()) if not c['id'].endswith('000')}
data={}
for kind,num,label,title,body,details in entries:
    key=kind[0]+num.zfill(3)
    assert key not in data and index[key].casefold()==html.unescape(title).casefold(),(kind,title)
    assert '<' not in body
    if kind=='word':
        typ,rarity=label.split(' · ')[1:]
        match=re.fullmatch(r'Discard (\d+) to activate · Held cost (\d+)<br>\s*Lore (\d+)\s*/\s*Context (\d+)\s*/\s*Complexity (\d+)',html.unescape(details).replace('\xa0',' '))
        assert match,(num,details)
        cost,held,*stats=map(int,match.groups())
        assert all(0<=i<=5 for i in stats)
        note=dict(group=typ,tag=rarity,cost=cost,held=held,stats=stats)
    else:
        pts,visitor,owner=map(int,re.fullmatch(r'(\d+) points per Page · (\d+)/(\d+) Letters for visitor/owner',details).groups())
        note=dict(group='LOT',tag=label.split(' · ')[1],stats=[pts,visitor,owner])
    data[key]=dict(title=html.unescape(title),body=html.unescape(body),**note)
assert len(data)==120 and data.keys()==index.keys()
(site/'read-data.js').write_text('const readings='+json.dumps(data,ensure_ascii=False,separators=(',',':'))+';\n')
print('Matched all 120 entries by deck, number and name.')

