from source import *
import re,html
kit=base.parents[1]/'christmas-2026'
def norm(s):return ' '.join(s.split())
reference=norm(html.unescape(re.sub('<[^>]*>','',(kit/'Hypertext-Reference.html').read_text())))
abilities={k:content(k) for k in cards if k.startswith('w')}
unconfirmed=[k for k,s in abilities.items() if norm(s) not in reference]
print('Exact abilities in the kit reference',90-len(unconfirmed),'of 90',unconfirmed)
assert len(abilities)==90 and not unconfirmed
assert len(lots)==30 and sum(row['cards'] for row in lots.values())==170
assert all((z['chapter_value_points'],z['portion_visitor_letters'],z['portion_owner_letters'])=={5:(8,1,2),6:(10,1,2),7:(14,2,3)}[z['cards']] for z in lots.values())
assert lots['l002']['recipe']['composition']==['NOUN','VERB','ADJECTIVE','NAME','TITLE']
assert 'that chosen player reveals one card' in abilities['w063'] and 'Then draw two cards' in abilities['w063']
(out/'reference-match.json').write_text(json.dumps(dict(abilities=abilities,reference=sha256((kit/'Hypertext-Reference.html').read_bytes()).hexdigest(),lots={k:z['recipe'] for k,z in lots.items()}),ensure_ascii=False,indent=1))
print('Verified Lot count, slots and rewards. Card data checked separately from raster legibility.')
