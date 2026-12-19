"""MIGHTY. Single-source layout proof, with no calls to generation or recognition."""
from pathlib import Path
import sys
HERE=Path(__file__).resolve().parent
B=HERE.parent/'box-02'
sys.path.insert(0,str(B))
from learn import load,bounds,copy,bbox,put
from base import *
from ink import plot,carriers
from audit import trimbox, measure, strength
from types import FunctionType

K='w003'
im,old,ref,card=load(K)
row=edition[K]
orig={f['role']:f for f in ref['fields']}
require(card['WORD']=='MIGHTY' and row['source_sha256'].startswith('a4d03df0b3b4b0a0'))
require(digest(T/'manifest.json').startswith('c75e87112e5b98ce'))
require(pixels(print_fit(im))==pixels(Image.open(R/row['print']).convert('RGB')))
require(pixels(old)==pixels(Image.open(B/'trial01/w003-original.png').convert('RGB')))
require(digest((R/row['source']).parents[1]/'card.json')==row['recipe']==selected[K]['source_sha256'])
require([card['STAT_'+n] for n in ('LORE','CONTEXT','COMPLEXITY')]==[3,4,4])
for p,n,q in [('left','HEBREW','OT'),('right','GREEK','NT')]:
    for tag,value in [('script',card[n]),('translit',card[n+'_TRANSLIT']),
                      ('refs',q+' Refs: '+card[q+'_REFS'])]:
        require(orig[p+'-'+tag]['text']==value)
for p,quote in zip(['OT','NT'],copy[K]):
    require(quote[0]==card[p+'_VERSE_REF'] and ' '.join(quote)==card[p+'_VERSE_LINE'])
trivia.verify(selected[K]['facts'],orig['trivia']['text'].split(' • '))
require(len(card['TRIVIA_BULLETS'])==3)
# y=770 is mostly the horizontal rule. Preserve the one connected tip of
# “your” on that row. Never include unrelated gold rule components.
def source_ink(image,rect):
    base=carriers(image,rect)
    if rect!=(80,685,956,770):return base
    wide=carriers(image,(80,685,956,771))
    tip,=[a for a in wide if a[0][1]<770 and a[0][3]==771]
    prev,=[a for a in base if a[0][:3]==tip[0][:3]]
    require(set(tip[1])-set(prev[1])=={(670,770)} and set(prev[1])<=set(tip[1]))
    return [tip if g is prev else g for g in base]
def collect():
    original=samples(K)
    read_all=FunctionType(samples.__code__,dict(samples.__globals__,carriers=source_ink))
    _,h,ts,rep,cc,hc=read_all(K)
    diff=[n for n,(u,v) in enumerate(zip(original[2],ts,strict=True)) if u['digest']!=v['digest']]
    require(diff==[34] and ts[34]['token']=='your' and ts[34]['b'][3]==771,diff)
    require(len(rep)==3 and rep==original[3] and len(ts)==36)
    require(all(e['overlap']>=.87 and e['coverage']>=.87 and
                min(m['fraction'] for m in e['matches'])>=.8 for e in rep))
    require(' '.join(t['token'] for t in ts)==card['ABILITY_TEXT'])
    require(len(cc)==len(original[4]) and h['digest']==original[1]['digest'])
    return dict(h,base=h['b'][3]),ts,rep
title,words,contacts=collect()
def stretch(tokens,s,space):
    return sum((w['b'][2]-w['b'][0])*s for w in tokens)+(len(tokens)-1)*space
def line(tokens,x,baseline,space,s):
    result=[]
    for t in tokens:
        a,b,r,d=t['b']
        # Use the stored coordinate precision before resampling. Otherwise
        # a near-integer can fall on a different sample on ledger replay.
        result.append((t,round(x,4),round(baseline+(b-t['base'])*s,4)))
        x+=s*(r-a)+space
    return result
# Boundaries are word offsets in the canonical ability. Continuous reading
# top to bottom, with the only paragraph break at the full stop after Sheol.
SPECS={
 'wide':dict(rect=(56,635,980,916), ends=[6,15,23,28,36], pitch=42,
             base=718,step=53,align='center',margin=46,space=12,top=646),
 'column':dict(rect=(56,635,493,1231),ends=[3,6,9,13,15,17,23,28,32,36],pitch=48,
             base=738,step=76,align='left',margin=39,space=12,top=656)
}
def position(name,g):
    v=SPECS[name]
    l,t,r,b=v['rect']
    cx=(l+r)/2
    s=1+g/100
    pos=[line([title],cx-stretch([title],s,0)/2,v['top']+31.2,0,s)]
    baseline=v['base']
    for a,e in pairwise([0]+v['ends']):
        if a:baseline+=v['step'] if a==15 else v['pitch']
        row=words[a:e]
        width=stretch(row,s,v['space'])
        require(width<=r-l-2*v['margin'],a,width)
        x=cx-width/2 if v['align']=='center' else l+v['margin']
        pos.append(line(row,x,baseline,v['space'],s))
    return pos
if __name__=='__main__':
    for name in SPECS:
        a,b,d=draw(im.copy(),position(name,20),20)
        print(name,b,d,[' '.join(w['word'] for w in ln) for ln in a])
    print('source tip, anchors, contacts and copy OK')
