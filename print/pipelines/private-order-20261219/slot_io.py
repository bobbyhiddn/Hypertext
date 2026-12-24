"""Read or record one known UI placement. No site access."""
import contextlib,io,sys,json
import chromium_files as art
import ledger
def apply(data,q):
    command=q['command']
    slot=q['slot']
    parts=(data,slot,q['editor_path'],q['editor_name'],q['field'],q['phase'])
    if command=='incoming':
        return {'dest':str(art.incoming(*parts))}
    if command!='record':raise ValueError('invalid command')
    result=art.record(*parts,q['dest'])
    with contextlib.redirect_stdout(io.StringIO()):
        ledger.export()
    return {'slot':slot,'result':result}
if __name__=='__main__':
    try:
        print(json.dumps(apply(ledger.current(),json.load(sys.stdin))))
    except Exception:
        sys.exit('Could not record the requested placement. Check the ledger and the field.')

