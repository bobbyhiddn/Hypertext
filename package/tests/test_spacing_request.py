"""Only original masters or deliberately broken records. Never a test render."""
import json

import pytest

from hypertext.pipeline import spacing_request as req

sr, sl = req.sr, req.sl


@pytest.fixture(scope="module")
def controls():
    return sl.index()


@pytest.mark.parametrize("key", ["w003","w004","l019","w006","w023","l027","l001","l030",
                                  "w036","w049","w058","w076","l028","w052"])
def test_exact_fields(controls, key):
    item = controls[1][key]
    if item["role"] == "Word":
        card = sr.recipe(item)[0]
        guide = sr.word_text(card, 15, item["art_observation"])
        data = sr.vd.canonical_prompt_content(card["content"])
        counts = {s: data[s] for s in sr.STATS}
        observed = {"counts": counts}
    else:
        guide = sr.lot_text(item, 15)
        observed = {"missing_after": [4] if key == "l019" else []}
    content = req.field(guide, req.CARD)
    record = dict(id=key, measurements=controls[0][key+"-15"]["measurements"],
                  label=item["label"], observations=observed)
    if item["role"] == "Word":
        lines = req._word(item, content, guide, record)
        result = "\n".join(lines)
        rows = req.field(result, "PIP_ROWS")
        assert [name for name, _ in rows] == ["LORE","CONTEXT","COMPLEXITY"]
        assert req.field(result, req.CARD) == {k:v for k,v in data.items() if k != "ART_PROMPT"}
        assert req.field(result, "CONTENT_ORDER") == req.WORD_ORDER
        assert "ART_PROMPT" not in result and "after rendering" not in result
        for name, row in rows:
            n = counts["STAT_"+name]
            assert row == ["filled"]*n + ["empty"]*(5-n)
        for patch in ({"STAT_LORE": 0}, {"NUMBER": "999"}, {"GREEK": "x"},
                      {"WORD": "xxx"}, {"ABILITY_TEXT": "draw"}, {"OT_REFS": "label"},
                      {"CARD_TYPE": "unknown"}, {"ART_PROMPT": "replace"}):
            with pytest.raises(ValueError):
                req._word(item, content|patch, guide, record)
        with pytest.raises(ValueError, match="ambiguous pips"):
            req._word(item, content, guide.replace("STAT PIPS:", "stamp:"), record)
    else:
        result = "\n".join(req._lot(item, content, guide, record))
        assert req.field(result, req.CARD) == content
        assert req.field(result, "CONTENT_ORDER") == req.LOT_ORDER
        assert all(v not in result for v in ("opponent_letters", "ART", "page_letters", "PIP_ROWS"))
        assert ("Restore the missing" in result) == (key == "l019")
        assert ("6 and 7 blank" in result) == (key == "l027")
        assert content["portion"] == ("PORTION VALUE: 2/3 LETTERS" if item["rules"]["cards"]==7
                                      else "PORTION VALUE: 1/2 LETTERS")
        for patch in ({"verse":"placeholder"}, {"context":"old"}, {"portion":"2/1 LETTERS"},
                      {"title":"COPY"}, {"chapter":"10"}, {"diagram":{}}, {"ART": "scene"}):
            with pytest.raises(ValueError):
                req._lot(item, content|patch, guide, record)


@pytest.mark.parametrize("fault", ["new_role","extra","swap","mime","drift","size","style","caption"])
def test_part_rejection(fault):
    # Byte-level parser faults, independent of the optical inspection.
    import base64
    images = (b"aaa", b"bbb")
    refs, parts = [], []
    for i, data in enumerate(images):
        label = f"[{i+1}]"
        refs.append(dict(label=label, bytes=len(data), sha256=req.sha(data)))
        parts += [{"text":"IMAGE "+label},
                  {"inlineData":{"mimeType":"image/png","data":base64.b64encode(data).decode()}}]
    payload = json.loads(req.encode_body(parts, "final"))
    c = payload["contents"][0]
    p = c["parts"]
    if fault == "new_role":
        c["role"] = "assistant"
    elif fault == "extra":
        p.insert(0, {"text":"preserve every position"})
    elif fault == "swap":
        p[1], p[3] = p[3], p[1]
    elif fault == "mime":
        p[1]["inlineData"]["mimeType"] = "image/jpeg"
    elif fault == "drift":
        p[3]["inlineData"]["data"] = "eA=="
    elif fault == "size":
        payload["generationConfig"]["imageConfig"]["imageSize"] = "1K"
    elif fault == "style":
        p[-1]["text"] += " all empty"
    elif fault == "caption":
        p[0]["text"] = "blank"
    with pytest.raises(ValueError):
        req.valid_body(req.dump(payload), refs, "final")


@pytest.mark.parametrize("key,gain", [("w000",15),("l000",20),("w001",True),
                                      ("w001",15.0),("w001",25),("l019",-1)])
def test_no_back_or_sizing_override(key,gain,tmp_path):
    ed = req.Edition(tmp_path,tmp_path,tmp_path)
    with pytest.raises(ValueError, match="not a front"):
        ed.build(key,gain,tmp_path)


def test_output_isolation(tmp_path):
    inside = tmp_path / "immutable"
    inside.mkdir()
    other = tmp_path / "shortcut"
    other.symlink_to(inside, target_is_directory=True)
    for p in (inside, inside/"trial", other/"trial", sr.ROOT/"trial"):
        with pytest.raises(ValueError):
            req.fresh(p, [inside])
