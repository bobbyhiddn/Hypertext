"""Measure all line budgets without drawing. Every area is expressed at master resolution."""
from contacts03 import *
def dims(k,j):
 a,t,s,lg=verse_parts(k,j)
 return [[v.width(q),v.ht(q),q.get('base',q['b'][3])-q['b'][1],q['b'][0]-prev['b'][2] if prev and q.get('line')==prev.get('line') else s] for prev,q in zip([None,None,a]+t,[v.labels(k)[j-1],a]+t)],lg
def survey(k):
 im=v.master(k)
 hd,ts,_=playing(k);f=language(k,im);A,B,H=f
 y=v.data['entries'][k]['observation']['body']['box'][3]
 sizes=[(v.width(q),v.ht(q),q['b'][1]) for q in [H]+A[2:]+B]
 obs=[]
 for ll in ([H]+A[2:],B):
  obs.append([z['b'] for z in ll])
 return dict(k=k,name=inventory[k]['name'],D=[dims(k,j)for j in (1,3)],gaps=v.ledger(k),sep=min(t['b'][1] for t in [H,B[0]])-v.labels(k)[3]['b'][3],play=v.labels(k)[0]['b'][1]-y,lang=obs,
  raw=[z['b'] for z in v.labels(k)],ability=[(a['token'],v.width(a),v.ht(a)) for a in ts])
if __name__=='__main__':
 with ProcessPoolExecutor(max_workers=4)as pool:out=list(pool.map(survey,W))
 write(D/'survey.json',out)
 print('widths',sorted((max((a[2]-a[0])+(b[2]-b[0])for a,b in zip(*r['lang'])),r['name'])for r in out)[-14:])
 print('refs',sorted((max(z[-1][2]-z[3][0] for z in r['lang']),r['name'])for r in out)[-12:])
