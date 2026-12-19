"""Print selection for Hypertext. All templates consume the same card selection."""
from pathlib import Path
import json, hashlib, collections, copy
HERE=Path(__file__).resolve().parent
ROOT=HERE.parent/'whole-face-01/review'
MAX_FACTS=3
def validate(facts):
    if not isinstance(facts,list) or not all(isinstance(s,str) and s.strip() for s in facts):
        raise ValueError('invalid fact')
    if len(set(' '.join(s.split()).casefold() for s in facts))!=len(facts):
        raise ValueError('duplicate trivia')
def selection(facts):
    validate(facts)
    return facts[:MAX_FACTS]
def print_record(card):
    """Return a separate print input. Sources can keep additional facts."""
    c=copy.deepcopy(card)
    facts=selection(c['content']['TRIVIA_BULLETS'])
    panels=c['layout']['panels']
    marks=[p for p in panels if p.get('label')=='TRIVIA' or p.get('bullets_key')=='TRIVIA_BULLETS']
    if len(marks)!=1 or marks[0].get('bullets_key')!='TRIVIA_BULLETS':
        raise ValueError('invalid trivia binding')
    c['content']['TRIVIA_BULLETS']=facts
    if facts: marks[0]['bullets_count']=len(facts)
    else: panels.remove(marks[0])
    return c
def verify(expected,placed):
    validate(expected)
    if len(expected)>MAX_FACTS or expected!=placed:
        raise ValueError('incorrect printed trivia')
def build():
    cards=json.loads((ROOT/'operator_review/ppaug-046-offline/edition.json').read_text())['cards']
    data={}
    for key,c in sorted(cards.items()):
        if c['role']=='back':continue
        entry=dict(label=c['label'],role=c['role'],facts=[],bullets_count=0)
        if c['role']=='Word':
            path=(ROOT/c['source']).parents[1]/'card.json'
            payload=path.read_bytes()
            card=json.loads(payload)
            if card['content']['WORD']!=c['label'] or int(card['content']['NUMBER'])!=int(key[1:]):
                raise ValueError(key)
            old,=[p for p in card['layout']['panels'] if p.get('label')=='TRIVIA']
            out=print_record(card)
            facts=out['content']['TRIVIA_BULLETS']
            mark,=[p for p in out['layout']['panels'] if p.get('label')=='TRIVIA']
            verify(card['content']['TRIVIA_BULLETS'],facts)
            entry.update(facts=facts,bullets_count=mark['bullets_count'],legacy_count=old['bullets_count'],
                         source_sha256=hashlib.sha256(payload).hexdigest(),characters=sum(map(len,facts)))
        elif c['role']!='Lot' or any('trivia' in s.lower() for s in c.get('observed',{})):
            raise ValueError(key)
        data[key]=entry
    if collections.Counter((v['role'],v['bullets_count']) for v in data.values())!={('Word',3):90,('Lot',0):30}:
        raise ValueError('Christmas deck changed')
    return data
if __name__=='__main__':
    data=build()
    assert build()==data
    for i in range(7):
        seq=list('abcdef'[:i])
        assert selection(seq)==seq[:3] and len(seq)==i
    for bad in ([],['a','b'],['b','a','c'],['a','b','c','d'],['a','b','b'],['a','b','c ']):
        try:verify(['a','b','c'],bad)
        except ValueError:continue
        raise AssertionError(bad)
    (HERE/'selection.json').write_text(json.dumps(data,ensure_ascii=False,indent=2,sort_keys=True)+'\n')
    print('adjusted layouts',sum(v.get('legacy_count',0)!=v['bullets_count'] for v in data.values()))
    print([(k,v['label'],v.get('characters')) for k,v in data.items() if v['label'] in ('MIGHTY','STONE','SCATTER')])
