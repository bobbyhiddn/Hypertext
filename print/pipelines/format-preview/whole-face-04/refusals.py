"""Only deliberate negative controls. No model call and no successful render."""
import sys
from check_spacing_review import offline
sys.addaudithook(offline)
import base64
from pathlib import Path
import tempfile
from collections import Counter
import json
import shutil
from hypertext.pipeline import spacing_receipt as adapter

q = adapter.req
sr = q.sr
here = Path(__file__).resolve().parent
a = here.with_name("whole-face-01")/"run-01"
b = here.with_name("whole-face-02")/"inspection-02"
c = here.with_name("whole-face-03")/"run-03"
ed = q.Edition(a,b,c)


def unchanged_control(facts, key):
    """Negative protocol fixture. Use only unaltered whole originals."""
    row = ed.cards[key]
    original = sr.verified(sr.ROOT/row["source"],row["source_sha256"])
    raw = original.read_bytes()
    data = dict(mimeType="image/png",data=base64.b64encode(raw).decode("ascii"))
    obj = dict(role="model",parts=[{"inlineData":data}])
    response = dict(modelVersion=q.sl.MODEL,candidates=[dict(content=obj,finishReason="STOP")])
    buf = sr.json_text(response).encode()
    control = dict(contract=adapter.CAPTURE, model=q.sl.MODEL, attempts=1,
                   request_sha256=q.sl.sha_text(sr.json_text(facts)+"\n"),
                   body_sha256=facts["body_sha256"],prompt_sha256=facts["prompt_sha256"],
                   reference_sha256=[v["sha256"] for v in facts["media"]],
                   response_sha256=q.sha(buf), no_fallback=True,
                   full_card_generation=True, postprocessed=False,
                   raw_sha256=q.sha(raw),raw_width=1024,raw_height=1536,raw_mime_type="image/png")
    return control, buf


def check(folder, tag, tmp, extended=False):
    key,n = tag.split("-")
    n = int(n)
    request = folder/tag
    facts = sr.load(request/"request.json")
    inbound = tmp/"inbound"
    inbound.mkdir()
    out = tmp/"forbidden"
    results = []
    def decline(test, expected, f=request):
        before = set(tmp.iterdir())
        try:
            adapter.inspect(ed,key,n,f,inbound,out)
        except ValueError as exc:
            assert expected in str(exc),(tag,test,expected,str(exc))
            results.append(dict(tag=tag,control=test,rejection=expected))
        else:
            raise AssertionError(f"{tag} {test} accepted")
        assert not out.exists() and set(tmp.iterdir()) == before, (tag,test)
    if facts["decision"]=="deficit":
        decline("no room","negative space")
        return results
    original, response = unchanged_control(facts,key)
    head, raw = inbound/"capture.json", inbound/"response.json"
    def stage(header,buf=response):
        head.write_text(sr.json_text(header))
        raw.write_bytes(buf)
    stage(original)
    decline("same face","unchanged source")
    if not extended:
        return results
    sibling = "l002" if key[0]=="l" else "w002"
    stage(*unchanged_control(facts,sibling))
    decline("other original","archived file")
    for field,bad in [("attempts",True),("attempts",2),("reference_sha256",original["reference_sha256"][::-1]),
                      ("request_sha256","wrong"),("model","old"),("body_sha256","wrong"),
                      ("prompt_sha256",facts["guide_sha256"]),("response_sha256","wrong"),
                      ("no_fallback",False),("full_card_generation",False),("spare","unused")]:
        stage(original|{field:bad})
        decline(field,"capture linkage")
    for field,bad,expected in [("raw_sha256","wrong","raw image linkage"),
                               ("raw_width",1664,"raw dimensions"),("raw_height",1536.0,"raw dimensions"),
                               ("raw_mime_type","image/jpeg","raw image linkage"),
                               ("postprocessed",True,"intervention"),("fallback",True,"intervention"),
                               ("other",{"stamp":True},"intervention")]:
        stage(original|{field:bad})
        decline(field,expected)
    stage(original)
    extra = inbound/"proof.png"
    extra.write_bytes(b"unwanted file")
    decline("extra file","unexpected capture")
    extra.unlink()
    other = tmp/"request"
    shutil.copytree(request,other)
    def record(x):
        (other/"request.json").write_text(sr.json_text(x)+"\n")
    for field,wrong in [("recipe",{}),("archive",{}),("gain",20),("target",{}),("reference_count",3),
                        ("media",facts["media"][::-1]),("approved",True)]:
        record(facts|{field:wrong})
        decline("changed "+field,"request identity",other)
    record(facts)
    wire = sr.load(request/"body.json")
    parts = wire["contents"][0]["parts"]
    text = parts[-1]["text"]
    for test,s in [("empty","Never fill any pip."),("extra","Generate a new Lot card."),
                   ("roles","PORTION VALUE: 2/1 LETTERS"),("copy","Add a line."),
                   ("alias","opponent_letters"),("foreign","Use the third image.")]:
        parts[-1]["text"]=text+"\n"+s
        (other/"body.json").write_text(sr.json_text(wire))
        decline(test,"wrong final payload",other)
    parts[-1]["text"]=text
    parts[1],parts[3]=parts[3],parts[1]
    (other/"body.json").write_text(sr.json_text(wire))
    decline("swapped images","wrong final payload",other)
    return results


if __name__=="__main__":
    root = here/sys.argv[1]
    rows = sr.load(root/"index.json")["requests"]
    results = []
    for item in rows:
        tag = item["tag"]
        with tempfile.TemporaryDirectory(dir=here/"tmp") as tmp:
            results.extend(check(root,tag,Path(tmp),extended=(tag in {"w003-15","l019-15"}
                                 and "--extended" in sys.argv)))
    totals = Counter(r["rejection"] for r in results)
    assert totals["unchanged source"]+totals["negative space"]==len(rows)
    print(len(rows),"plans",len(results),"negative controls",totals)
    sr.write(here/(root.name+"-failures.json"),sr.json_text(results))
