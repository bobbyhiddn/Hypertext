from pathlib import Path
p=Path('/home/cap/deliveries/hypertext/print-prep-02')
s=(p/'regress.py').read_text().replace('from copy import deepcopy','from copy import deepcopy\nfrom checks03 import strict').replace("r['text']=='for morter”'", "r['group']==1 and 'morter' in r['text']").replace("update(text='they for morter”')","update(text='they for morter”')").replace("['dst'][1]-=12","['dst'][1]-=25")
s=s.replace(" z=card('l019')", """ for label,edit in [
  ('crossbar shift',lambda z:z['geometry'].update(cross=983)),
  ('moving divider',lambda z:z['geometry']['outline'][2].__setitem__(0,518)),
  ('full-width verse',lambda z:z['geometry'].update(fixed=3)),
  ('ability ornament',lambda z:z['geometry'].update(split=2)),
  ('verse left of spine',lambda z:z['fields'][0]['dst'].__setitem__(0,81)),
  ('wrong language order',lambda z:z['fields'].reverse())]:
  z=card('w023');edit(z);reject(label,lambda:strict(z))
 bad('wrong verse mask','w014',lambda z:z['fields'][2].update(mask='swap'))
 bad('dropped NAKED ink','w023',lambda z:z['fields'].pop(3))
 bad('new letter in STONE','w008',lambda z:z['ability'][1][0].update(mask='different'))
 z=card('l019')""")
Path('regress.py').write_text(s)
