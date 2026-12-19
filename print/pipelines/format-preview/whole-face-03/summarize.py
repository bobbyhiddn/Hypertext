"""Concise, machine-verifiable differences. v2 remains the archive, not a request."""
from context import *
import csv
from collections import Counter
root=OUT/'run-03'
idx=read(root/'inspection.json')
assert idx['candidates']==0 and not idx['approved'] and not idx['model_called'] and not idx['released']
assert len(idx['plans'])==240 and len(idx['backs'])==2
audit=read(OUT/'placements.json')
mixed={(v['id'],v['stress']):v['check'] for v in audit['mixed']}
fields=['Card','Name','Enlargement','Status','Heading height in original pixels',
        'Earlier height budget','Corrected height target','Spare rows in plan','Tightest gap in plan',
        'Prior wrap with 1 pixel uncertainty','Prior wrap with 2 pixel uncertainty',
        'New four lines with 1 pixel uncertainty','Best sampled mixed gaps with 2 pixel uncertainty',
        'Signs seen','Signs required','Full card reviewed']
rows=[];counts=Counter()
for item in idx['plans']:
    k=item['id'];n=item['gain'];tag=f'{k}-{n}'
    q=root/tag
    assert hashfile(q/'limits.json')==item['limits_sha256']
    z=read(q/'limits.json')
    assert hashfile(q/'guide.txt')==item['guide_sha256']==z['guide_sha256']
    assert not any(z[x] for x in ('live_request','candidate','print_approved','art_approved','released'))
    m=z['measurements'];a=z['observations'];row=[k,z['label'],str(n)+'%']
    if k in study:
        h=a['heading']['height']
        prev=study[k][str(n)]['heading_h']
        counts[n,'corrected']+=int(prev!=h)
        row.extend([m['scope'],h,prev,m['grow_heading_to'],m['remaining'],m['closest_rows']])
        if k in prior16:
            cases=audit['original'][k][str(n)]
            for d in (1,2):
                v=cases[d]
                counts[n,d,'prior']+=int(v['room'])
                row.append(f"{v['spare']} rows / {878-v['max_width']} columns")
                final=mixed[k,d] if n==15 and (k,d) in mixed else v
                counts[n,d,'retry']+=int(final['room'])
        else:row.extend(['',''])
        if k in ('w006','w023') and n==15:
            row.extend([mixed[k,d]['spare'] for d in (1,2)])
        else:row.extend(['',''])
        row.extend(['',''])
    else:
        row+=['missing plus 4 to 5' if k=='l019' else 'ribbon required']+['']*9
        row.extend([len(a['plus']),a['slots']-1])
    row.append('No')
    assert len(row)==len(fields)
    rows.append(row)
assert len(rows)==240 and len({(v[0],v[2]) for v in rows})==240
with (OUT/'layout-audit.csv').open('w',encoding='utf-8-sig',newline='') as f:
    w=csv.writer(f);w.writerow(fields);w.writerows(rows)
print(counts)
print('unchanged',[(k, [audit['original'][k]['15'][d]['spare'] for d in (1,2)]) for k in prior16 if not audit['original'][k]['15'][2]['room']])
print('selected',[(k,z['spare']) for k,z in mixed.items()])
print('Totals',idx['totals'])
