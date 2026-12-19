"""Build variations of the already checked proof format. Caption text stays off the cards."""
from stock import *
b=F/'box-02'
a=(b/'pages.py').read_text().replace('from base import *','from stock import *').replace("k=='l002'","k.startswith('l')").replace('Hypertext-Boxes','Hypertext-Fit').replace('load(k)[1]','original(k)[1]').replace('TEXT BOX STUDIES','READING STUDIES')
a=a[:a.index('cards=')]+"""cards=['w013','w023','l019','l027']
notes={
 'w013':('Which cards in Sheol can you take?',
 'Look for the restriction about a card type in one of your Pages. Compare the full-width lines with the two columns.',
 'The tabs beside the verses free up space above. Check the last line of the third fact near the gold rule.'),
 'w023':('Who chooses the card to reveal?',
 'Find the instruction after the reveal. The two cards from Sheol must match the type of the revealed card.',
 'The p in “player.” and the th in “then” touched. The same letters in “player” and “that” on this card supply them.'),
 'l019':('What separates the two ADJECTIVEs?',
 'The original omitted a plus between slots four and five. The new layouts repeat the first plus from this card.',
 'Count three VERBs, two ADJECTIVEs and one NOUN. A Chapter is worth 10 points. A Portion pays 1 or 2 Letters.'),
 'l027':('Which slots form a pair?',
 'Look for the brace beneath the last two slots. Those two stay blank. The first five slots each call for a different type.',
 'Compare the rewards. A Chapter is worth 14 points. A Portion pays the visitor 2 Letters and the owner 3.')}
""" +a[a.index('def sheet('):]
a=a.replace('Read each verse with its reference, then follow the column down to the language notes.', 'Read each verse with its reference. The two language panels and all three facts keep their original spacing.')
a=a.replace('The icons, joins and context keep their original size.', 'Icons and joins keep their size. The verse and context stay in place.')
a=a.replace("   lot=k.startswith('l')","   lot=k.startswith('l')\n   folder=home/(('lots' if lot else 'words')+d.name)").replace('d/(stem+', 'folder/(stem+')
a=a.replace('lot else \'Ability heading and text\'', 'lot else \'Ability heading and text\'')
(home/'sheets.py').write_text(a)
c=(b/'verify.py').read_text();c=c[c.index('import re,tempfile'):]
c=c[:c.index('d=base/')] + """p=home/'pages01'
out={'duplicate_matches':[same(home/(f+'01'),home/(f+'02')) for f in ('lots','words','pages')],'pdf':{},'checks':[]}
require(out['duplicate_matches']==[570,38,4],out['duplicate_matches'])
""" +c[c.index('sheet=Image.new'):]
c=c.replace('Hypertext-Boxes','Hypertext-Fit').replace("k=='l002'","k.startswith('l')").replace('            pg=i+1',"            d=home/('lots01' if k in lots else 'words01')\n            pg=i+1")
(home/'papercheck.py').write_text((home/'checks_header.py').read_text()+c)
