"""Apply the existing study page template to the sealed two-width Word samples."""
from word4 import *
def pinned_source(name):
 path=previous/name
 require(read(previous/'manifest.json')['deck-03/'+name]==digest(path),name)
 return path.read_text()
def change(s,a,b,n=1):
 require(s.count(a)==n,a)
 return s.replace(a,b)
lead="""from word4 import *
from proof import Canvas,ImageReader,HexColor,fm
home=root
names=['Original','D   Title band','E   Stacked','F   Columns']
sample=['Christmas print','One continuous rule','One step per box','Left, then right']
cards=['w001','w014','w057','w090']
notes={
 'w001':('Who draws the extra cards?',
 'Each player draws once. Only the player using GRACE draws three more and gains a Letter.',
 'Find Ephesians 2:8 in the right column. Compare the line breaks in the longer quotation.'),
 'w014':('Which cards can you discard?',
 'Find “CONTEXT four or more” and check that the card comes from your hand. Then gain one Letter.',
 'Two lines touch in Hebrews 6:14. The quotation stays intact, with the heading moved beside it.'),
 'w057':('When do you take two cards?',
 'Compare both revealed cards. Follow the condition in F from the top of the right column.',
 'Proverbs 17:14 stays in one piece. The longer second passage wraps to the right of its heading.'),
 'w090':('What happens after every hand goes into Sheol?',
 'Each player draws one card from the Tower. The player using FLOOD draws four more.',
 'Look at the end of Matthew 24:39. Its closing mark ran into the old frame. Check it beside the new margin.')}
"""
s=pinned_source('sheets.py')
s=lead+s[s.index('def sheet'):]
s=change(s,"(('lots' if lot else 'words')+d.name)","('cards'+d.name)")
s=change(s,'Hypertext-Fit-','Hypertext-Flow-')
s=change(s,"'Read each verse with its reference. The two language panels and all three facts keep their original spacing.'","'Read each verse with its reference. Both language panels and all three facts keep their original spacing.'")
s=change(s,'The longer second passage','The second passage')
(root/'flowpages.py').write_text(s)
p=pinned_source('papercheck.py')
p="""from flowpages import *
base=home
import subprocess
def validate(tag,pic,k,g):
 d=root/'cards01'
 rec=read(d/(tag+'.json'))
 out,tr,z=render(k,g,tag[-1])
 z['breaks']=compose(k)[3]
 require(rec==json.loads(json.dumps(z)) and not rec['held'] and rec['approved'] is False)
 require(pixels(out)==pixels(img(d/(tag+'-native.png')))==rec['native'])
 require(pixels(pic)==pixels(tr)==rec['trim'])
 return dict(id=tag,trim=rec['trim'])
"""+p[p.index('import re,tempfile'):]
p=change(p,"('lots','words','pages')","('cards','pages')")
p=change(p,'[570,38,4]','[1369,4]')
p=change(p,"('lots01' if k in lots else 'words01')","'cards01'")
p=change(p,'Hypertext-Fit-','Hypertext-Flow-')
(root/'verifyflow.py').write_text(p)
