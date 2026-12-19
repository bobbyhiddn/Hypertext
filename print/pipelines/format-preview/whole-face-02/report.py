"""One record per playable face. Distinguish empty space from real print quality."""
from common import *
from make_index import build
import csv
from collections import Counter
def main():
    limits=json.loads(build())
    assert limits==read(ref/'review/operator_review/ppaug-046-offline/limits.json')
    words=read(here/'words.json')
    lots=read(here/'lot-checks.json')
    assert len(words)==90 and len(lots)==30
    assert set(words)|set(lots)=={k for k,v in edition.items() if v['role']!='back'}
    fields=['ID','Name','Kind','15% result','20% result','Specific hold at 15%','Condition for a full-card proof']
    for n in ['15','20']:
        fields.extend(n+'% '+t for t in ['Word lines','Word extra rows required','Word blank rows available',
                            'Word spare rows','Lot minimum sign gap in source pixels','Lot ribbon field in print pixels',
                            'Lot ribbon notch in print pixels'])
    fields+=['Christmas source SHA256','Christmas print SHA256']
    rows=[]
    for key in sorted(words)+sorted(lots):
        m=edition[key]
        word=key in words
        both=words[key] if word else lots[key]
        extra=[]
        states=[]
        for n in ['15','20']:
            z=both[n]
            q=limits[key+'-'+n]
            p=q['measurements']
            assert q['source']==m['source_sha256']
            if word:
                forecast=z['mode']=='forecast'
                assert z['available']-z['need']==z['spare']==p['remaining']
                assert p['blocked']==(z['spare']<0)
                kind='Estimate' if forecast else 'Intact lettering measured'
                states.append(kind+' / '+('short' if p['blocked'] else 'room on paper'))
                extra.extend([len(z['widths']),z['need'],z['available'],z['spare'],'','',''])
            else:
                assert z['diagram']['feasible'] and z['diagram']['sign_air']==p['sign_air']
                assert bool(z['missing'])==p['blocked']==(key=='l019')
                states.append('Missing sign / hold' if p['blocked'] else 'Room with revised ribbon')
                extra.extend(['','','','',z['diagram']['sign_air'],z['ribbon']['inner_span'],z['ribbon']['notch']])
        if word:
            held=both['15']['mode']=='forecast'
            action='Verify original letter shapes and line breaks on a complete face.'
            if held:action='Resolve unclear ink from a clean reference. Keep the full ability intact.'
            if key=='w052':action='Confirm which line owns the dot. Preserve it and verify the full ability.'
            if key=='w006':action='Check four lines against clean lettering. Only one row remains at 15%.'
            if key=='w023':action='Check four lines against clean lettering. A row is missing at 20%.'
            if key=='w013':action='Verify the three-line setting at 15%. Three rows are missing at 20%.'
        else:
            held=bool(both['15']['missing'])
            action='Verify both rewards and the revised ribbon. Check every label, corner, icon and plus.'
            if held:action='Verify the missing plus between slots 4 and 5 on a complete new face.'
            if key=='l027':action='Keep the brace and PAIR under slots 6 and 7. Check the ribbon and diagram.'
            if key=='l024':action='Check the ribbon and the narrow sign gaps. Only five pixels remain at 20%.'
        row=[key,m['label'],'Word' if word else 'Lot',*states,'Yes' if held else 'No',action,
             *extra,m['source_sha256'],m['print_sha256']]
        assert len(row)==len(fields)
        rows.append(list(map(str,row)))
    assert len(rows)==len(set(r[0] for r in rows))==120
    assert sum(r[5]=='Yes' for r in rows)==17
    assert {r[1] for r in rows if r[4].endswith('short')}=={'NAKED','REMEMBER'}
    assert all(not r[3].endswith('short') for r in rows)
    assert all(not t.startswith(('=','@','+')) for row in rows for t in row)
    dest=here/'Hypertext-Fit.csv'
    with dest.open('w',newline='',encoding='utf-8-sig') as f:
        csv.writer(f).writerows([fields]+rows)
    with dest.open(newline='',encoding='utf-8-sig') as f:
        assert list(csv.reader(f))==[fields]+rows
    print('15 percent',Counter(r[3] for r in rows))
    print('20 percent',Counter(r[4] for r in rows))
    print('Specific holds',', '.join(r[1] for r in rows if r[5]=='Yes'))
    print('Samples',*[r[:7]+r[10:14]+r[17:21] for r in rows if r[0] in ('w006','w023','l019','l024','w052')],sep='\n')
    for path in [dest,here/'Hypertext-Reading-Scale.pdf']:
        h=hashfile(path)
        print(path.name,path.stat().st_size,' '.join(h[i:i+16] for i in range(0,64,16)))
if __name__=='__main__':main()
