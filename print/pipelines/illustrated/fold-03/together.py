"""Re-check the six actual deck PDFs alongside the new guide, in a fresh scratch area."""
from edition import *
import sys, csv, types, tempfile, re
def same_files(a,b):
    make=lambda d:{str(p.relative_to(d)):digest(p) for p in d.rglob('*') if p.is_file()}
    baseline=make(a)
    require(baseline and baseline==make(b),'build differences')
    return baseline
def suite(d,peer):
    seals()
    twinned=same_files(d,peer)
    require(len(twinned)>=26)
    sys.path.insert(0,str(M))
    # stock imports another, older module called audit for trimbox.
    import importlib.util
    spec=importlib.util.spec_from_file_location('matched_press_audit',M/'audit.py')
    audit=importlib.util.module_from_spec(spec)
    spec.loader.exec_module(audit)
    require(Path(audit.__file__).resolve()==M/'audit.py')
    # audit5 uses a temporary directory for uncompressed files. Keep it here.
    def scratch(**kw):
        require(kw=={'dir':M})
        return tempfile.TemporaryDirectory(dir=ROOT)
    audit.tempfile=types.SimpleNamespace(TemporaryDirectory=scratch)
    cited=list(csv.DictReader((d/'abilities.csv').open()))
    evidence=read(M/'verified.json')
    catalogue=read(M/'cards.json')
    refs=read(d/'cuts.json')
    report=dict(guide=digest(d/TITLE),twins=len(twinned),cases={},physical=None,chosen=None)
    labels=[r['label'] for r in catalogue['cases']['D15']]
    ids=[f'w{j:03d}' for j in range(1,91)]+[f'l{j:03d}' for j in range(1,31)]
    for code in CASES:
        rows=catalogue['cases'][code]
        require([r['id'] for r in rows]==ids and [r['label'] for r in rows]==labels)
        require([sum(r.get(k,0) for r in rows) for k in ['facts','slots','joins']]==[270,170,140])
        require(all(r['facts']==(3 if n<90 else 0) for n,r in enumerate(rows)))
        for line in cited:
            r=rows[int(line['Number'])-1]
            require(r['label']==line['Name'] and line['Printed ability']==r['ability'])
        for cut in refs:
            r=rows[ids.index(cut['card'])]
            ref=cut['matched'][code]
            require(ref['native']==r['native'] and ref['front']==r['front'])
            require(ref['window']==cut['guide'] and rgb(native(r).crop(cut['crop']))==cut['guide'])
        meta=read(M/'print01'/(code+'.json'))
        deck=M/'print01'/meta['file']
        text=sp.check_output(['pdftotext','-layout',deck,'-'],text=True)
        require(len(re.findall(r'READING\s+PROOF\s+03',text))==30,code)
        for i,row in enumerate(rows):
            first=meta['pages'][(i//8)*2][i%8]
            last=meta['pages'][(i//8)*2+1][4*(i%8//4)+3-i%4]
            require(first['card']==last['card']==row['id']==first['image'])
            require(first['sha']==row['trim'] and last['sha']==catalogue['backs'][row['id'][0]+'000']['trim'])
        stats=audit.audit5(code)
        require(stats==evidence['proofs'][code] and stats['sha']==meta['sha']==digest(deck))
        report['cases'][code]=dict(**stats,guide_windows=len(refs),cited=len(cited),fronts=120)
        print(code,'guide, cited abilities and all',stats['images'],'image placements independently checked',flush=True)
    seals()
    require(len(cited)==19 and len(refs)==11)
    return report
if __name__=='__main__':
    one,two=sys.argv[1:3]
    require(one!=two and all(s in ['first','second'] or re.fullmatch('test[0-9]+',s) for s in (one,two)))
    result=suite(ROOT/one,ROOT/two)
    dest=ROOT/'together.json'
    if dest.exists():require(result==read(dest))
    else:write(dest,result)
    print('Verified two equivalent builds, 66 illustration checks and 1,440 deck placements.')
