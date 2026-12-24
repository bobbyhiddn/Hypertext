"""Isolate only the whole-pixel Word margin operation. No Lot code in this exporter."""
from pathlib import Path
D=Path(__file__).resolve().parent
orig=D.parent/'gamecrafter-20261214'
def extract(name):
 s=(orig/(name+'.py')).read_text().split("if __name__")[0]
 return '\n'.join(t for t in s.splitlines() if not t.startswith(('from air import','from profiles import','from template import','from placement import','  from labels import')))+'\n'
s=extract('air').split('def desc(')[0]+extract('profiles')+extract('template').split('def lot(')[0]
t=extract('placement').split('def run(k)')[0]
assert t.count(" if k[0]=='l':")==1
s+=t[:t.index(" if k[0]=='l':")]+" assert k.startswith('w') and k!='w000'\n"+t[t.index(' o,_,_,top,_,bottom,_=word(im)'):]
s+=extract('labels')
q=extract('scan').split('def check(folder)')[0]
q=q.replace("folder,k,info=task","folder,k,info,source=task")
q=q[:q.index(" orig=")]+''' orig=source/(k+'.png')
'''+q[q.index(' a=Image.open'):]
s+=q
assert 'lot(' not in s and 'build01' not in s and "k[0]=='l'" not in s
(D/'word_edges.py').write_text(s)
