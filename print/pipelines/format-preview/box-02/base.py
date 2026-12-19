from pathlib import Path
import sys
base=Path(__file__).resolve().parent
F=base.parent;T=F/'template-02'
sys.path.insert(0,str(T))
from export import *
from fields import *
from PIL import ImageDraw
from itertools import pairwise
from functools import lru_cache
from math import floor,ceil
import subprocess,platform
pins=read(T/'manifest.json')
def pinned(f,group='outputs'):
 require(digest(f)==pins[group][str(f.relative_to('/home/cap'))]['sha256'],str(f))
 return f
for f in T.glob('*.py'):pinned(f,'code_and_checks')
@lru_cache(None)
def load(k):
 im=master(k)
 a=read(pinned(T/'draft01'/(k+'-20A.json')))
 require(edition[k]==a['source'])
 current=cropprint(print_fit(im))
 require(pixels(current)==pixels(Image.open(pinned(T/'draft01'/(k+'-original.png')))))
 c=None
 if k[0]=='w':
  c=trivia.print_record(read(pinned((R/edition[k]['source']).parents[1]/'card.json','inputs')))['content']
  trivia.verify(selected[k]['facts'],c['TRIVIA_BULLETS'])
 return im,current,a,c
