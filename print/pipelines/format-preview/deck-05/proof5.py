"""Late-contact print comparison. Use the same artwork, caption faces and trim as Flow."""
from deck5 import *
import flowpages
home=BASE5
root=BASE5
cards=['w011','w019','w020','w028']
names=flowpages.names
sample=flowpages.sample
notes={
 'w011':('Which card can you take from Sheol?',
 'Look for “LORE four or more” and check the final draw. The reference on the right is John 3:13.',
 'The y comes from the second “your”. The intact RE in RIGHTEOUS is enlarged 5% to match this word.'),
 'w019':('When do you gain the Letter?',
 'Follow the cards to the bottom of the Tower. E puts the final reward in a box of its own.',
 'Compare “type” and “bottom”. The joined strokes come from the same words on BROTHER and DOVE.'),
 'w020':('How many Pages need to meet the condition?',
 'Read the second box in E. Check the total LORE of one Page before taking the extra draw.',
 'The g in “Pages” comes from PERFECT and the T in “Tower” from GOOD. Check both against the original.'),
 'w028':('Where does the three-card draw begin?',
 'Find the extra draw after the condition. In F, read down the left column before starting the right.',
 'The g in “Pages” comes from PERFECT. The d in “cards” comes from “add” on this card.')}
def make5(suffix):
 require(suffix.isdigit() and len(suffix)==2)
 flowpages.home=BASE5;flowpages.cards=cards;flowpages.notes=notes
 d=BASE5/('pages'+suffix)
 flowpages.sheet(Path(suffix),d)
 for g in [15,20]:
  (d/f'Hypertext-Flow-{g}.pdf').rename(d/f'Hypertext-Lettering-{g}.pdf')
def port5():
 src=PRIOR4/'verifyflow.py';require(digest(src).startswith('c84c3cceae4dc727'))
 s=src.read_text()
 for a,b in [('from flowpages import *','from proof5 import *'),('=render(k,g,tag[-1])','=render5(k,g,tag[-1])'),
   ("z['breaks']=compose(k)[3]","z['breaks']=plain5(compose(k)[3])"),('[1369,4]','[267,4]'),('Hypertext-Flow-','Hypertext-Lettering-')]:
  require(s.count(a)==1,a)
  s=s.replace(a,b)
 target=BASE5/'paper5.py'
 if target.exists():require(s==target.read_text())
 else:target.write_text(s)
 for q in ['checks','work']:(BASE5/q).mkdir(exist_ok=True)
if __name__=='__main__':
 port5()
 for suffix in sys.argv[1:]:make5(suffix)
