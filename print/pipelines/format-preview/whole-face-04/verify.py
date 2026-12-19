"""Verify the 240 input dossiers and recorded rejection receipts."""
from pathlib import Path
from collections import Counter
import json
import csv
import hashlib

d=Path(__file__).resolve().parent
def read(p):
    return json.loads(p.read_bytes())
def sha(path):
    return hashlib.sha256(path.read_bytes()).hexdigest()

def check():
    index=read(d/"requests/index.json")["requests"]
    tags=[i["tag"] for i in index]
    assert len(set(tags))==len(tags)==240
    assert [i[:-3] for i in tags[:6]]==["w003","w004","l019","w006","w023","l027"]
    assert {t[:-3] for t in tags[:120]}=={t[:-3] for t in tags[120:]}
    assert [i[-2:] for i in tags]==["15"]*120+["20"]*120
    cases={}
    for part in range(3):
        root=d/("rejections-%d"%part)
        assert {f.stem for f in root.iterdir()}==set(tags[part::3])
        for t in tags[part::3]:
            lst=read(root/(t+".json"))
            assert lst and all(z["tag"]==t for z in lst)
            assert len(lst)==(35 if t in ("w003-15","l019-15") else 1)
            assert t not in cases
            cases[t]=lst
    tally=Counter(r["rejection"] for rows in cases.values() for r in rows)
    assert tally=={"unchanged source":238,"negative space":2,"archived file":2,
                   "unexpected capture":2,"capture linkage":22,"raw dimensions":4,
                   "raw image linkage":4,"request identity":14,
                   "wrong final payload":14,"intervention":6}
    with (d/"audit.csv").open() as f:
        rows=list(csv.DictReader(f))
    assert len(rows)==len(index)
    for row,r in zip(rows,index,strict=True):
        tag=r["tag"]
        folder=d/"requests"/tag
        assert row["id"]+"-"+row["gain"]==tag and row["plan"]==r["decision"]
        assert sha(folder/"request.json")==row["request_sha256"]==r["request_sha256"]
        v=read(folder/"request.json")
        assert v["approved"] is v["released"] is v["live_request"] is v["model_called"] is False
        if r["decision"]=="deficit":
            assert cases[tag][0]["rejection"]=="negative space"
            assert not (folder/"body.json").exists()
        else:
            assert cases[tag][0]["rejection"]=="unchanged source"
            assert sha(folder/"body.json")==v["body_sha256"]==row["body_sha256"]
    assert all(not list(d.rglob(f)) for f in ("hold.json","generation.json",
             "generation-provenance.json","fixed-elements.json","capture.json","response.json"))
    assert all(x["loaded_box"] is None and x["printed_reading"] is None and
               x["uncoached_chapter"] is None for x in [read(d/"guide-match.json")])
    assert sha(d/"guide-match.json")==sha(d.with_name("whole-face-03")/"guide-match.json")
    with (d/"fixed_control.csv").open() as f:
        crops=list(csv.DictReader(f))
    assert len(crops)==240 and all(int(s["changed"])>0 for s in crops)
    assert {k:sum(1 for s in crops if s["enlarge"]==k) for k in ("BICUBIC","LANCZOS")}=={
        "BICUBIC":120,"LANCZOS":120}
    print(len(tags),"plans",sum(tally.values()),"refusals",dict(tally))
    print("No retained captures, candidates, stamps, holds or approvals.")
    print("One distinct authorization target",tags[0],sha(d/"requests"/tags[0]/"body.json")[:16])

if __name__=="__main__":
    check()
