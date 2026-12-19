"""Independently read the finished, inline, file-only requests."""
import base64
import csv
import hashlib
import io
import json
from pathlib import Path
from collections import Counter
from PIL import Image

here = Path(__file__).resolve().parent
root = here / "requests"
src = here.with_name("whole-face-01")
repo = src / "review"
v3 = here.with_name("whole-face-03") / "run-03"
def digest(blob):
    return hashlib.sha256(blob).hexdigest()
def read(path):
    return json.loads(path.read_bytes())
def field(t,k):
    s, = [x.split("=",1)[1] for x in t.splitlines() if x.startswith(k+"=")]
    return json.loads(s)


def verify():
    cards = read(repo/"operator_review/ppaug-046-offline/edition.json")["cards"]
    result = read(root/"index.json")
    assert result["approved"] is result["model_called"] is False and result["new_faces"] == 0
    assert len(result["requests"]) == 240
    assert {r["tag"] for r in result["requests"]} == {
        f"{key}-{n}" for key, row in cards.items() if row["role"] != "back" for n in (15,20)}
    for key in ("w000","l000"):
        assert cards[key]["role"] == "back"
        for part in ("source","print"):
            assert digest((repo/cards[key][part]).read_bytes()) == result["backs"][key][part]
    assert set(result["backs"]) == {"w000","l000"}
    assert set(f.name for f in root.iterdir()) == {"index.json"} | {r["tag"] for r in result["requests"]}
    guide_cards = {}
    guide = here.parents[1]/"illustrated/fold-02"
    with (guide/"abilities.csv").open() as f:
        for word,*row in list(csv.reader(f))[1:]:
            guide_cards[word] = row
    assert len(guide_cards) == 19
    matched = set()
    blocked, counts, rows = [], Counter(), []
    wires = set()
    for rec in result["requests"]:
        tag = rec["tag"]
        key,gain = tag.split("-")
        gain = int(gain)
        q = cards[key]
        path = root/tag
        fact = read(path/"request.json")
        assert digest((path/"request.json").read_bytes()) == rec["request_sha256"]
        assert fact["id"] == key and fact["gain"] == gain and fact["role"] == q["role"]
        assert fact["decision"] == rec["decision"]
        assert all(fact[k] is False for k in ("model_called","live_request","approved","released"))
        assert fact["no_fallback"] is fact["original_control"] is True
        assert fact["model"] == "gemini-nano-banana-3" and fact["mode"] == "fix"
        assert fact["reference_count"] == len(fact["media"]) == 2
        before = src/"run-01"/tag
        assert fact["reference_pack_sha256"] == digest((before/"reference-pack.json").read_bytes())
        assert fact["source_sha256"] == q["source_sha256"] == digest((repo/q["source"]).read_bytes())
        assert fact["print_sha256"] == q["print_sha256"] == digest((repo/q["print"]).read_bytes())
        assert fact["template_sha256"] == q["template"]
        limits = read(v3/tag/"limits.json")
        assert digest((v3/tag/"limits.json").read_bytes()) == fact["v3_limits_sha256"]
        frozen = (v3/tag/"guide.txt").read_bytes()
        assert digest(frozen) == limits["guide_sha256"] == fact["guide_sha256"]
        old = frozen.decode()
        visible = field(old,"EXACT_CANONICAL_CONTENT_JSON")
        m = limits["measurements"]
        audit = fact["original_checks"]
        if key.startswith("w"):
            counts["original pip checks"] += audit["pips"]
            assert audit["pips"] == 15 and not audit["stamp"] and audit["cost"] and audit["rarity"]
            for col in ("LORE","CONTEXT","COMPLEXITY"):
                assert audit["counts"]["STAT_"+col] == visible["STAT_"+col]
            assert fact["archive"]["file_sha256"]==q["recipe"]
            assert fact["archive"]["prompt_sha256"]==q["stored_prompt"]
            assert fact["recipe"]["file_sha256"]==digest((before/"card.json").read_bytes())
            assert digest((before/"original.json").read_bytes())==q["recipe"]
            if gain==15:
                for f in ("metadata_test","art_observation","title_warning"):
                    counts[f] += bool(fact["archive"][f])
                if m["scope"]=="forecast":
                    counts["source ink holds"]+=1
        else:
            assert audit["icon_band"] and audit["reward_lines"] == 2
            if gain==15:
                for f in ("signs","slots","outlines"):
                    counts[f] += audit[f]
        rows.append(dict(id=key,card=q["label"],gain=gain,role=q["role"],plan=fact["decision"],
                         request_sha256=rec["request_sha256"],final_text_sha256=fact.get("prompt_sha256",""),
                         body_sha256=fact.get("body_sha256",""),measured_scope=m["scope"],
                         spare_native_rows=m.get("remaining",""),issues=" ".join(fact["status"])))
        if m.get("remaining",0)<0:
            assert rec["decision"]=="deficit" and not (path/"body.json").exists()
            assert not {"body_sha256","body_bytes","prompt_sha256"} & set(fact)
            blocked.append((tag,m["remaining"]))
            continue
        raw=(path/"body.json").read_bytes()
        assert rec["decision"]=="rehearsal-only" and digest(raw)==fact["body_sha256"]
        assert len(raw)==fact["body_bytes"] and fact["body_sha256"] not in wires
        wires.add(fact["body_sha256"])
        obj=json.loads(raw)
        assert set(obj)=={"generationConfig","contents"}
        assert obj["generationConfig"]=={"responseModalities":["IMAGE"],
                                         "imageConfig":{"aspectRatio":"2:3","imageSize":"2K"}}
        msg,=obj["contents"]
        assert set(msg)=={"parts","role"} and msg["role"]=="user"
        a,image,b,template,t=msg["parts"]
        for i,(desc,p,role,sha) in enumerate([(a,image,"current_card",q["source_sha256"]),
                                              (b,template,"template",q["template"])]):
            media=fact["media"][i]
            assert media["role"]==role and media["position"]==i+1
            assert desc=={"text":"IMAGE "+media["label"]}
            assert media["label"].startswith(f"[{i+1}] = {role.upper()}:")
            assert set(p)=={"inlineData"} and p["inlineData"]["mimeType"]=="image/png"
            data=base64.b64decode(p["inlineData"]["data"],validate=True)
            assert digest(data)==sha==media["sha256"]
            with Image.open(io.BytesIO(data)) as im:
                assert im.size==(media["width"],media["height"]) and im.format=="PNG"
                im.verify()
        text=t["text"]
        assert set(t)=={"text"} and digest(text.encode())==fact["prompt_sha256"]
        assert text.splitlines()[-2:]==old.splitlines()[-2:]
        assert all(v in text.splitlines()[-2] for v in field(old,"GLOBAL")["negative"])
        assert text.count("NEGATIVE GRAMMAR:")==1 and "SPACING=" in text
        assert text.count(f"by {gain}% in both dimensions")==1
        assert text.count("EXACT_CANONICAL_CONTENT_JSON=")==1 and "Never substitute a font" in text
        assert not any(s in text.lower() for s in (
            "after rendering","never fill any pip","all fifteen stat pips empty",
            "generate a new","revision instructions","legacy refs","page_letters",
            "page value:", "opponent_letters","template's '- set'", "see reference",
            "art_prompt", "style matching:", "style verification", "example card",
            "maintain exact positioning of all", "all left empty", "no filled stat pips"))
        shown=field(text,"EXACT_CANONICAL_CONTENT_JSON")
        space=field(text,"SPACING")
        assert space=={k:v for k,v in m.items() if k not in ("scope","blocked","restore_at_4_5",
                       "available","remaining","need","uncertainty_px","closest_rows")}
        if key[0]=="w":
            visible.pop("ART_PROMPT")
            assert visible==shown
            assert field(text,"CONTENT_ORDER")==["HEADER","ART","STATS","ABILITY","OT_VERSE","NT_VERSE",
                                                 "ORIGINAL_LANGUAGES","TRIVIA","FOOTER"]
            original=read(before/"original.json")["content"]
            for name,value in shown.items():
                expected=original[name]
                if name in ("OT_REFS","NT_REFS"):
                    expected=name[:2]+" Refs: "+expected.strip()
                if name in ("RARITY_ICON","RARITY_TEXT"):
                    expected=expected.upper()
                assert expected==value,(key,name)
            assert field(text,"TYPE")==field(old,"TYPE") and field(text,"RARITY")==field(old,"RARITY")
            assert "art_panel_height_fraction" not in text and "picture pixel for pixel" in text
            for name,(label,states) in zip(("LORE","CONTEXT","COMPLEXITY"),field(text,"PIP_ROWS"),strict=True):
                n=original["STAT_"+name]
                assert n>=1 and name==label and states==["filled"]*n+["empty"]*(5-n)
            name=shown["WORD"]
            if name in guide_cards:
                assert guide_cards[name]==[str(int(key[1:])),shown["CARD_TYPE"],shown["RARITY_TEXT"],
                        *[str(shown["STAT_"+s]) for s in ("LORE","CONTEXT","COMPLEXITY")],shown["ABILITY_TEXT"]]
                matched.add(name)
            counts["Word bodies"]+=1
        else:
            assert visible==shown and all(shown[k]==v for k,v in q["observed"].items())
            assert "ART" not in field(text,"CONTENT_ORDER") and "PIP_ROWS=" not in text
            assert field(text,"CONTENT_ORDER")==["header","title","flavor","chapter","portion","verse",
                                                 "diagram","context_heading","context","footer"]
            n=q["rules"]["cards"]
            assert shown["upper_right"]==["CARD COUNT",f"{n}-CARD"]
            assert shown["chapter"]==f"CHAPTER VALUE: { {5:8,6:10,7:14}[n]} POINTS"
            assert shown["portion"]==("PORTION VALUE: 2/3 LETTERS" if n==7 else "PORTION VALUE: 1/2 LETTERS")
            assert shown["diagram"]["between"]==["+"]*(n-1)
            assert ("Restore the missing plus between slots 4 and 5" in text)==(key=="l019")
            assert ("slots 6 and 7 blank" in text)==(key=="l027")
            assert len(shown["diagram"]["slot_labels"])==n
            assert space["ribbon_trim_px"]["inner_span"]==(552 if gain==15 else 576)
            counts["Lot bodies"]+=1
        counts[str(gain)+" percent bodies"]+=1
    assert matched==set(guide_cards)
    assert sorted(blocked)==[("w013-20",-3),("w023-20",-1)]
    assert len(wires)==238
    assert [counts[x] for x in ["Word bodies","Lot bodies","original pip checks","signs","slots",
            "outlines","source ink holds","title_warning","metadata_test","art_observation"]]==[
            178,60,2700,139,170,319,16,18,31,4]
    for tag in ("w003","w004","l019","w006","w023","l027"):
        for n in ("15","20"):
            d=tag+"-"+n
            for f in (here/"pilots-03"/d).iterdir():
                assert f.read_bytes()==(root/d/f.name).read_bytes(),(d,f.name)
    print(dict(counts))
    print(len(wires),"distinct complete bodies",sorted(blocked),"excluded",len(matched),"guide abilities")
    with (here/"audit.csv").open("w",newline="") as f:
        w=csv.DictWriter(f,fieldnames=rows[0])
        w.writeheader()
        w.writerows(rows)


if __name__=="__main__":
    verify()
