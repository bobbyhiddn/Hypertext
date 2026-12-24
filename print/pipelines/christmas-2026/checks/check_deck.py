"""Check the Q1 print masters against the game, the latest faces and their history."""
import collections,hashlib,json,subprocess
from pathlib import Path
from PIL import Image, ImageChops
from hypertext.lots.rules import load_lot_rules
from hypertext.tgc.processor import prepare_for_print
R=Path("series/2026-Q1")
D=Path(__file__).resolve().parent
G=Path("/home/cap/Code/Hypertext-Game")
def get(p):return json.loads(p.read_text())
def sha(p):return hashlib.sha256(p.read_bytes()).hexdigest()
def source_equal(p,rev):
    blob=subprocess.check_output(["git","show",rev+":"+str(p)])
    if blob.startswith(b"version https://git-lfs.github.com/spec/v1"):
        return (f"oid sha256:{sha(p)}".encode() in blob.splitlines() and
                f"size {p.stat().st_size}".encode() in blob.splitlines())
    return blob==p.read_bytes()
def verify(p,t):
    with Image.open(p) as im, Image.open(t) as m:
        assert m.format=="PNG" and m.size==(825,1125) and m.mode=="RGB",t
        assert im.format=="PNG",p
        assert not ImageChops.difference(prepare_for_print(im),m).getbbox(),t
    return {"source":str(p),"source_sha256":sha(p),"print":str(t),"print_sha256":sha(t)}
rows=[]; kinds=collections.Counter(); last=[]; words=set(); ph={x["id"]:x for x in load_lot_rules()}
for deck,count,stem,back in [("cards",90,"card","templates/card_back.png"),("lots",30,"lot","templates/lots/Lot_Back.png")]:
    masters=sorted((R/"tgc_prep"/deck).glob("batch_*/*.png"))
    assert len(masters)==count
    sources=sorted((R/deck).glob("*/card.json")) if deck=="cards" else get(R/"lots/manifest.json")["lots"]
    assert len(sources)==count
    for n,(src,t) in enumerate(zip(sources,masters),1):
        assert t.name==f"{stem}_{n:03d}.png"
        if deck=="cards":
            c=get(src)["content"]; label=c["WORD"]; kinds[c["CARD_TYPE"]]+=1
            assert int(c["NUMBER"])==n and label not in words
            words.add(label)
            out=src.parent/"outputs"; p=out/"card_1024x1536.png"
            e=get(out/"visual-gate.json")
            if not (e["passed"] and e["candidate"]["sha256"]==sha(p)):
                last.append((n,label))
            assert (Image.open(p).size==(1024,1536))
        else:
            label=src["name"]; p=Path(src["path"]); rule=ph[n]
            assert src["id"]==n and label==rule["name"] and src["recipe"]==rule["recipe"]
            assert (src["chapter_value_points"],src["portion_visitor_letters"],src["portion_owner_letters"])==(rule["points"],rule["visitor_letters"],rule["owner_letters"])
            if sha(p)!=src["sha256"]:
                rev={27:"6ff913e6",28:"3794eaac"}[n]
                assert source_equal(p,rev),(p,rev)
                print("Earlier manifest predates repair. Exact repaired file confirmed",n,label,rev)
        rows.append(dict(deck=deck,id=n,label=label,**verify(p,t)))
    rows.append(dict(deck=deck,id=0,label="BACK",**verify(Path(back),R/"tgc_prep"/deck/"back"/(stem+"_back.png"))))
    print(deck,count,"faces and back match the current frame fit exactly")
    assert (G/"data"/(deck+".lua")).read_bytes()==(D/(deck+".lua")).read_bytes()
print("Word types",kinds,"Current gate exceptions",last)
assert len({r["print_sha256"] for r in rows})==122
assert kinds==dict(NOUN=16,VERB=20,ADJECTIVE=20,NAME=16,TITLE=18)
assert not last
(D/"deck.json").write_text(json.dumps(rows,indent=2)+"\n")
print("PASS. All 120 faces and both backs are unique. Game exports agree.")
