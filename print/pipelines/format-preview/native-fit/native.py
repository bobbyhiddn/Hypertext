"""All coordinates measured on the native 1024 x 1536 scan or in 300 dpi trim units."""
from pathlib import Path
import sys,io,csv,os,json,math
from collections import Counter,defaultdict
D=Path(__file__).resolve().parent
O=D.with_name('original-type')
sys.path.insert(0,str(O));sys.dont_write_bytecode=True
from lotstudy import *
from measure import inkcheck,measures
sx=689/1024;sy=1034/1536
scale=(sx+sy)/2
def to_x(x):return round((x-31)/sx)
def to_y(y):return round((y-8)/sy)
def trim_to_native(b):
 x,y,X,Y=b;return [to_x(x),to_y(y),to_x(X),to_y(Y)]
old=json.loads((out/'plan.json').read_text())
def overview():
 selected=['w003','w004','w005','w013','w016','w089','w087','w076','w038','w017']
 chart=Image.new('RGB',(932,146*len(selected)),'#fcf7ee')
 for i,k in enumerate(selected):
  im=get(k,True)
  box=(54,650,986,788)
  chart.paste(im.crop(box),(0,i*146))
  print(k,trim_to_native((83,469,677,526)),stats[k]['bands'])
 chart.save(D/'words.png')
 chart=Image.new('RGB',(944,3*459),'#faf8f3')
 for i,k in enumerate(['l019','l027','l029']):
  im=get(k,True);chart.paste(im.crop((40,662,984,1121)),(0,459*i))
  print(k,lots[k]['recipe'])
 chart.save(D/'lots.png')
if __name__=='__main__':overview()

