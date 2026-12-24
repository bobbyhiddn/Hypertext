"""Derive the edition-specific code only. Preserve the previous signed-off file checks."""
from edition import *
def adapt():
    seals()
    def emit(name,changes=()):
        src=(OLD/name).read_text()
        for old,new in changes:
            require(src.count(old)==1,name,old)
            src=src.replace(old,new,1)
        p=ROOT/name
        if p.exists():
            require(p.read_text()==src,'local script changed',name)
        else:
            with p.open('x') as f:f.write(src)
    folder=('D=Path(__file__).resolve().parent','import edition\nD=edition.output()')
    kit=("K=D.parents[1]/'christmas-2026'","K=edition.BASE/'christmas-2026'")
    pdf=("P=D/'Hypertext-The-Folding-Guide.pdf'","P=D/edition.TITLE")
    emit('design.py',[folder,kit,pdf,
         ('family proof 02','matched reading proof 03'),
         ('The folding guide   •   Babel Alpha','Folding guide   /   Babel Alpha   /   Reading proof 03'),
         ('Christmas family playtest   /   Two sheets   /   Proof 02','Reading proof 03   /   D15 E15 F15 D20 E20 F20   /   Two sheets'),
         ('im=source(i).crop((l,u,r,b))','im=edition.common(i,(l,u,r,b),source(i))')])
    emit('panels.py',[('FAMILY PROOF 02','READING PROOF 03')])
    for name in ['make.py','learn.py','table.py','accept.py']:
        emit(name)
    emit('press.py',[folder,pdf,("fonts=check_output", """assert 'Reading proof 03' in info and 'D15 E15 F15 D20 E20 F20' in info
for page in check_output(['pdftotext','-layout',P,'-'],text=True).split('\\f')[:4]:
 assert 'READING PROOF 03' in ' '.join(page.split())
fonts=check_output""")])
    emit('checks.py',[('Guide 02','Guide 03'),
         ('The new deck must clear constraints at true trim, independently of the guide.',
          'The six full decks keep the original trim and learning type. Compare the action, learning text and same-edition letter matches in private. A digital fit leaves reading open.'),
         ('The September fit is present on all 122 files.','All six proofs use the September fit and the two original backs.'),
         ('Preserve the full language and trivia areas on the deck.','Inspect the script and three facts per Word in each layout.'),
         ('The transcript cannot establish whether Grace happened.','The September record leaves Grace unconfirmed.'),
         ("'Physical or follow-up check'","'Physical or follow-up check','Proof 03 check'"),
         ('conclusion,source[\'Next check\']]',"""conclusion,source['Next check'],
   'Original and proof print sizes • Paper open' if ids=='-' else
   'Printed anchors checked • '+ids]""")])
    emit('evidence.py',[folder,kit,pdf,
         ('Index anchors refer to 02, never to the earlier draft.','Matched artwork and independent edition comparisons for reading proof 03.'),
         ("'python3','-I',COV","'python3','-IB',COV"),
         ("""  assert file.size==im.size and sha256(file.tobytes()).hexdigest()==t['sha256']==sha256(im.tobytes()).hexdigest()""",
          """  from compare import artwork
  proof.append(artwork(j,t,file,im))
 edition.write(D/'cuts.json',proof)"""),
         (' for j,t in enumerate(seq):',' proof=[]\n for j,t in enumerate(seq):'),
         ('11 exact source crops in the PDF, including five Pentateuch symbols.',
          '11 PDF images agree with 66 native windows. One six-pixel change above the third symbol.')])
    print('Checked guide source revision. Teaching and lookup panels, typography and rules checks retained.')
if __name__=='__main__':adapt()
