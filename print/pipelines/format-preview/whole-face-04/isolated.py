"""Exercise the two separate CLI entry points with refusal inputs only."""
from pathlib import Path
import subprocess
import sys
import tempfile
import json

root = Path(__file__).resolve().parent
repo = root.with_name("whole-face-01") / "review"
sys.path.insert(0,str(repo/"tools"))
args = [str(root.with_name(base)/sub) for base,sub in [
       ("whole-face-01","run-01"),("whole-face-02","inspection-02"),("whole-face-03","run-03")]]
cli = [sys.executable,"-B","tools/rehearse_spacing.py",*args]
v3 = [sys.executable,"-B","tools/inspect_spacing_return.py",*args]


def fail(cmd, reason):
    result=subprocess.run(cmd,cwd=repo,text=True,capture_output=True)
    assert result.returncode!=0 and reason in result.stderr, (result.returncode,result.stderr[-500:])
    print("Rejected", reason)


def only_control(path,tag):
    # This starts under the guard from refusals before loading the package.
    from refusals import ed,unchanged_control,sr,adapter
    k=tag.split("-")[0]
    req=root/"requests"/tag
    facts,refs=ed.verify(req,k,15,path)
    d=path/"capture"
    d.mkdir()
    head,raw=unchanged_control(facts,k)
    (d/"capture.json").write_text(sr.json_text(head))
    (d/"response.json").write_bytes(raw)
    normalized,lineage=adapter.capture(d,facts)
    assert normalized==(sr.ROOT/ed.cards[k]["source"]).read_bytes()
    assert lineage["normalized_sha256"]==lineage["raw_sha256"]
    adapter._stage(path/"staged",facts,refs,normalized,lineage)
    meta=sr.load(path/"staged"/"generation-provenance.json")
    assert meta["prompt"]["final_text_sha256"]==facts["prompt_sha256"]
    assert meta["prompt"]["sha256"]==facts["guide_sha256"]
    assert meta["prompt"]["body_sha256"]==facts["body_sha256"]


if __name__=="__main__":
    if len(sys.argv)==3:
        only_control(Path(sys.argv[1]),sys.argv[2])
        sys.exit(0)
    with tempfile.TemporaryDirectory(dir=root/"tmp") as folder:
        p=Path(folder)
        for flag in ("--live","--style","--prompt","--model","--fix-mode","--lot"):
            fail([*cli,"export",str(p/"forbidden"),flag],"unrecognized arguments")
            assert not (p/"forbidden").exists()
        for key in ("w003","l019"):
            print(key,flush=True)
            tag=key+"-15"
            scratch=p/key
            scratch.mkdir()
            subprocess.run([sys.executable,"-B",str(Path(__file__)),str(scratch),tag],
                           check=True,cwd=repo)
            stage=scratch/"staged"
            output=scratch/"forbidden"
            fail([*cli,"inspect",key,"15",str(root/"requests"/tag),str(scratch/"capture"),str(output)],
                 "unchanged source")
            fail([*v3,str(stage),key,"15",str(output)],"unchanged source")
            assert not output.exists()
            meta=stage/"generation-provenance.json"
            orig=meta.read_bytes()
            record=json.loads(orig)
            record["settings"]["fallback_used"]=True
            meta.write_text(json.dumps(record))
            fail([*v3,str(stage),key,"15",str(output)],"forbidden intervention")
            assert not output.exists()
        print("12 independent CLI refusals. No surviving record.")
