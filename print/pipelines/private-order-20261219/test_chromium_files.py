"""Offline fixtures only. Temporary files stay separate from editor evidence."""
import tempfile
from pathlib import Path
from unittest.mock import patch
import chromium_files as mod
from ledger import KIT, HERE, current
from verify import test

def rejected(fn,*args,**kwargs):
    try: fn(*args,**kwargs)
    except ValueError: return
    raise AssertionError('unsafe input accepted')
def run():
    rows=current()
    assert len(rows)==223
    assert len({v['expected'] for v in rows.values()})==222
    assert sum(v['part'] in ('Words','Lots') for v in rows.values())==122
    with tempfile.TemporaryDirectory(dir=HERE,prefix='scratch-check-') as name:
        tmp=Path(name)
        with patch.object(mod,'BASE',tmp), patch.object(mod,'INBOX',tmp/'incoming'), \
             patch.object(mod.ledger,'log') as events:
            for key,r in rows.items():
                if not r['editor_path']:
                    r['editor_path']=mod.GAME+'/'+mod.TYPES[r['part']]+'/00000000-0000-0000-0000-000000000001'
                    r['editor_name']=r['title']
                r.update(status='blank in editor',saved_sha256='')
                loc=(rows,key,r['editor_path'],r['editor_name'],r['field'])
                file=KIT/r['expected']
                if r['part'] in ('Words','Lots'):
                    rejected(mod.upload_source,*loc,confirmed_blank=True)
                else:
                    assert mod.upload_source(*loc,confirmed_blank=True)==file
                for phase in ('original','reopened'):
                    p=mod.incoming(*loc,phase)
                    p.write_bytes(file.read_bytes())
                    assert mod.check(*loc,phase,p)[-1]=='identical file'
                    rejected(mod.check,*loc,'original' if phase=='reopened' else 'reopened',p)
                rejected(mod.upload_source,*loc)
            r=rows['W001']
            loc=(rows,'W001',r['editor_path'],r['editor_name'],'Face')
            for url,n,field in [(rows['L001']['editor_path'],r['editor_name'],'Face'),
               (r['editor_path'],'card_002','Face'),(r['editor_path'],r['editor_name'],'Back'),
               (r['editor_path']+'?x=1',r['editor_name'],'Face')]:
                rejected(mod.incoming,rows,'W001',url,n,field,'original')
            p=mod.incoming(*loc,'original')
            p.write_bytes((KIT/rows['W002']['expected']).read_bytes())
            assert mod.record(*loc,'original',p)=='different pixels'
            rejected(mod.incoming,*loc,'original')
            assert mod.upload_source(*loc)==KIT/r['expected']
            saved=(tmp/r['evidence'])
            assert saved.read_bytes()==p.read_bytes()
            saved.write_bytes(b'corrupted fixture')
            rejected(mod.upload_source,*loc)
            p=mod.incoming(*loc,'reopened')
            p.write_bytes((KIT/r['expected']).read_bytes())
            assert mod.record(*loc,'reopened',p)=='identical file'
            rejected(mod.upload_source,*loc)
            assert events.call_count==2
    print('Passed. All 223 expected placements in both phases, swapped cards, incorrect field, component, name, URL, phase, absent and changed backup. No live evidence written.')
if __name__=='__main__':
    test()
    run()
