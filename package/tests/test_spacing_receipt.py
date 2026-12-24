"""Reject-only receipt tests. Images are unchanged archive controls."""
import base64
import json

import pytest

from hypertext.pipeline import spacing_receipt as bridge

req = bridge.req
sr, sl = req.sr, req.sl


@pytest.fixture(scope="module")
def source():
    item = sr.edition()["w003"]
    return sr.verified(sr.ROOT / item["source"],item["source_sha256"]).read_bytes()


def _response(raw):
    inline = dict(mimeType="image/png", data=base64.b64encode(raw).decode())
    obj = dict(role="model", parts=[dict(inlineData=inline)])
    return dict(modelVersion=sl.MODEL, candidates=[dict(content=obj, finishReason="STOP")])


@pytest.mark.parametrize("fault", [
    "another model", "missing", "blocked", "truncated", "empty", "duplicate",
    "extra text", "no image", "two images", "thought", "wrong role", "blocked rating",
    "bad base64", "different MIME", "edited", "unrecognized", "signed"
])
def test_bad_response(fault):
    r = _response(b"deliberately not an image")
    c = r["candidates"][0]
    content = c["content"]
    parts = content["parts"]
    if fault == "another model":
        r["modelVersion"] = "other"
    elif fault == "missing":
        del r["modelVersion"]
    elif fault == "blocked":
        r["promptFeedback"] = {"blockReason":"SAFETY"}
    elif fault == "truncated":
        c["finishReason"] = "MAX_TOKENS"
    elif fault == "empty":
        r["candidates"] = []
    elif fault == "duplicate":
        r["candidates"].append(c)
    elif fault == "extra text":
        parts.append({"text":"correction"})
    elif fault == "no image":
        parts.clear()
    elif fault == "two images":
        parts.extend(parts)
    elif fault == "thought":
        parts[0]["thought"] = True
    elif fault == "wrong role":
        content["role"] = "user"
    elif fault == "blocked rating":
        c["safetyRatings"] = [{"blocked":True}]
    elif fault == "bad base64":
        parts[0]["inlineData"]["data"] = "%!"
    elif fault == "different MIME":
        parts[0]["inlineData"]["mimeType"] = "image/jpeg"
    elif fault == "edited":
        r["usageMetadata"] = {"details":[{"edited":True}]}
    elif fault == "unrecognized":
        c["replacement"] = "original"
    elif fault == "signed":
        r["signed"] = True
    with pytest.raises(ValueError):
        bridge.decode_response(bridge._parse(sr.json_text(r).encode()))


@pytest.mark.parametrize("bad", [b'{"x":1,"x":1}',b'{"x":NaN}',b'{"x":Infinity}',b'[]'])
def test_reject_ambiguous_json(bad):
    with pytest.raises(ValueError):
        bridge._parse(bad)


@pytest.mark.parametrize("flag", ["fixed_elements","stamp","postprocessed","watermarked",
                                  "substituted_font","fallback_used","layered","composite",
                                  "fallback_model","painted_overlay"])
def test_hidden_intervention(flag):
    with pytest.raises(ValueError,match="intervention"):
        bridge._parse(json.dumps({"usageMetadata":{"items":[{flag:1}]}}).encode())


def test_bytes_of_original_unchanged(source):
    blob, size = bridge.preserve_scale(source)
    assert size == (1024,1536) and blob == source


def test_corrupt_image(source):
    with pytest.raises((OSError, ValueError, RuntimeError)):
        bridge.preserve_scale(source[:16])


def test_nonuniform_template_rejected():
    p = sr.ROOT/"templates/card/v001/composed/adjective/uncommon/template_1024x1536.png"
    with pytest.raises(ValueError, match="nonuniform"):
        bridge.preserve_scale(p.read_bytes())


def test_disallow_foreign_override(monkeypatch):
    monkeypatch.setenv("GEMINI_IMAGE_MODEL","other")
    with pytest.raises(ValueError, match="unexpected image model"):
        bridge.decode_response(_response(b"unused"))


def test_capture_only_reads_plain_files(tmp_path):
    elsewhere = tmp_path/"elsewhere"
    elsewhere.write_text("{}")
    folder = tmp_path/"capture"
    folder.mkdir()
    (folder/"capture.json").symlink_to(elsewhere)
    (folder/"response.json").write_text("{}")
    facts = {"decision":"rehearsal-only"}
    with pytest.raises(ValueError,match="linked"):
        bridge.capture(folder,facts)
    (folder/"fixed-elements.json").write_text("{}")
    with pytest.raises(ValueError,match="unexpected capture"):
        bridge.capture(folder,facts)
    with pytest.raises(ValueError,match="negative space"):
        bridge.capture(folder,{"decision":"deficit"})
