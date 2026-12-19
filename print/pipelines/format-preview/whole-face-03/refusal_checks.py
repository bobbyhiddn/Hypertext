"""Exercise CLI checks on genuine, unchanged originals. No image created or edited."""
from pathlib import Path
import sys
import tempfile
from check_spacing_review import offline
sys.addaudithook(offline)
from hypertext.pipeline import spacing_precision as p
from hypertext.pipeline import spacing_review as sr
out=Path(__file__).resolve().parent
src=out.with_name('whole-face-01')/'run-01'
prev=out.with_name('whole-face-02')/'inspection-02'
cur=out/'run-03'
locks=p.sl.index()
reg=p.regions(locks[1])
def decline(fn,fragment):
    try:fn()
    except ValueError as exc:
        assert fragment in str(exc),(str(exc),fragment)
        return
    raise AssertionError(fragment)
seen=[]
with tempfile.TemporaryDirectory(dir=out/'tmp') as root:
    tmp=Path(root)
    for k in ('w003','w004','w006','w023','w052','l019','l027','l002'):
        tag=k+'-15'
        rec,guide,pack=p.prepare(src,prev,k,15,locks,reg)
        q=tmp/tag
        q.mkdir()
        report=tmp/(tag+'-report')
        snap=sr.ROOT/locks[1][k]['source']
        (q/'card_1024x1536.png').write_bytes(snap.read_bytes())
        gen=dict(status='success',mime_type='image/png',model=p.sl.MODEL,width=1024,height=1536,attempts=1,
                 output_sha256=sr.digest(snap),reference_count=2)
        refs=sr.load(src/tag/'reference-pack.json')
        if pack:
            for val,path in zip(refs['references'],pack.paths,strict=True):val['resolved_path']=path
        settings=dict(mode='fix',model=p.sl.MODEL,full_card_generation=True,response_modalities=['IMAGE'],
                      image_size='2K',aspect_ratio='2:3',reference_count=2)
        sr.write(q/'generation.json',sr.json_text(gen))
        meta=dict(contract='hypertext.full-card-generation-provenance/v1',settings=settings,reference_pack=refs,
                  reference_pack_sha256=rec['reference_pack_sha256'],prompt=dict(sha256=rec['guide_sha256']),
                  output=dict(gemini_output_sha256=sr.digest(snap),sha256=sr.digest(snap),
                              generation_metadata_sha256=sr.digest(q/'generation.json')))
        def call():
            return p.inspect_return(src,prev,cur,q,k,15,report)
        for change,reason in [({},'unchanged source'),({'prompt':{'sha256':'wrong'}},'wrong guide'),
                              ({'settings':dict(settings,fallback_used=True)},'intervention')]:
            (q/'generation-provenance.json').write_text(sr.json_text(dict(meta,**change)))
            decline(call,reason)
            assert not report.exists() and sr.digest(snap)==sr.digest(q/'card_1024x1536.png')
            seen.append([k,reason])
print(len(seen),'return rejections. No report, edits or approvals.')
