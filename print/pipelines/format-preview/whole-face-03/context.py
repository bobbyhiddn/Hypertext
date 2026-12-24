"""Read-only bridge to the archived studies. All new evidence goes here."""
from pathlib import Path
import sys
OUT=Path(__file__).resolve().parent
PREV=OUT.with_name('whole-face-02')
sys.path.insert(0,str(PREV))
from common import *
from envelope import safeguards,profiles
from spacing import pieces_for
from reserves import reserve_extra
from functools import cache
from itertools import product,pairwise
from statistics import median
study=read(PREV/'words.json')
assert here==PREV and len(study)==90 and len(prior16)==16
def audit(k):
    im=source(k)
    d,p,u=read_lines(k,im)
    assert not d['edge'] and not d['cross']
    tokens=content(k).split()
    words=pieces_for(d,p,5)
    if len(words)!=len(tokens):return []
    # Only take one-to-one segmentations, with plausible widths. No OCR correction.
    return [(t,i,j,l,r,b,pts) for i,(t,(j,l,y,r,Y,b,pts)) in enumerate(zip(tokens,words))]
def rng(v):
    vals=list(v)
    return [min(vals),median(vals),max(vals)] if vals else None
