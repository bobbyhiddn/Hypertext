from pack import *
# Derive the print imposition and independent PDF reader from the previous known-good pair.
header="""from pathlib import Path
import sys
base=Path(__file__).resolve().parent
sys.path.insert(0,str(base.parent/'print-prep-03'))
"""
s=(P/'press.py').read_text()
s=s[:s.index("if __name__")]
s=s.replace("Hypertext-Christmas-Proof-03.pdf","Hypertext-Parallel-Home.pdf").replace("Christmas proof   /   03","Parallel   /   01").replace("Proof 03","Parallel 01").replace('proof 03.','proof 01.')
(D/'press01.py').write_text(header+s)
s=(P/'verify_print.py').read_text()
s=s[:s.index("if __name__")]
s=s.replace('from press import *','from press01 import *').replace('Christmasproof/03','Parallel/01')
s=s.replace("checks=guide(ix)","checks=guide(base.parent/'print-prep-03'/'run01')")
(D/'verify01.py').write_text(s)
