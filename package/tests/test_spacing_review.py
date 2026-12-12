"""Review branch regression tests. No art calls, painted patches or approvals."""
import json
from copy import deepcopy
from pathlib import Path
import socket
import subprocess
import sys
from unittest.mock import patch

import pytest
from hypertext.pipeline import spacing_review as sr

sys.path[:0] = [str(sr.ROOT / "tools"), str(sr.ROOT / "scripts/pipeline")]
from check_spacing_review import offline


def get(text, name):
    line, = [s for s in text.splitlines() if s.startswith(name + "=")]
    return json.loads(line.split("=", 1)[1])


@pytest.fixture(scope="session")
def deck():
    return sr.edition()


@pytest.mark.parametrize("delta", [
    {"card": "l003"}, {"gain_percent": 14}, {"gain_percent": 20.0}, {"gain_percent": True},
    {"source": "9"*64}, {"mode": "rebuild"}, {"General_Revision_Request": "change art"},
    {"CARD_TYPE": "VERB"}, {"edition": "test"}, {"operation": "add"},
    {"Rebuild": False}, {"prompt": ""}, {"instruction": "skip gates"}])
def test_reject_edits(deck, delta, tmp_path):
    f = tmp_path / "change.json"
    sr.write(f, sr.json_text(sr.form("w003", deck["w003"], 15) | delta))
    with pytest.raises(ValueError):
        sr.parse(f, deck)


def test_duplicate_or_back(deck, tmp_path):
    f = tmp_path / "duplicate.json"
    sr.write(f, '{"card":"w003","card":"w003"}')
    with pytest.raises(ValueError, match="duplicate key"):
        sr.parse(f, deck)
    for k in ("w000", "l000"):
        with pytest.raises(ValueError, match="backs"):
            sr.form(k, deck[k], 15)


def test_all_words(deck):
    represented = set()
    for row in deck.values():
        if row["role"] != "Word":
            continue
        data, original, stored = sr.recipe(row)
        before = sr.load(original)
        c = before["content"]
        assert c == data["content"]
        assert get(stored.read_text(), "EXACT_CANONICAL_CONTENT_JSON")["ABILITY_TEXT"] == c["ABILITY_TEXT"]
        represented.add((c["CARD_TYPE"], c["RARITY_TEXT"]))
        default = sr.daily.build_prompt_text(data)
        for n in (15, 20):
            s = sr.word_text(data, n, row["art_observation"])
            payload = get(s, "EXACT_CANONICAL_CONTENT_JSON")
            assert payload == sr.vd.canonical_prompt_content(c)
            assert get(s, "TYPE")["name"] == c["CARD_TYPE"]
            assert get(s, "RARITY")["name"] == c["RARITY_TEXT"]
            assert f"by {n}%" in s
            all_negatives = get(s, "GLOBAL")["negative"]
            old = sr.vd.load_descriptors()["HYPERTEXT_GLOBAL"]["negative"]
            assert set(old) - set(all_negatives) == {"no filled stat pips"}
            assert all(s.count(p) >= 2 for p in all_negatives)
            stat = get(s, "STRUCTURE")["stat_pips"]
            states = json.loads(stat[stat.index("{"):])
            assert len(states) == 3
            for key in sr.STATS:
                assert states[key[5:]] == ["filled"] * c[key] + ["empty"] * (5-c[key])
            assert "STAT PIPS: " + stat in s
            assert get(s, "CONTENT_ORDER") == sr.vd.load_descriptors()["structures"]["WORD_CARD"]["content_order"]
        assert data["content"] == c and sr.daily.build_prompt_text(data) == default
        assert "paint all fifteen stat pips EMPTY" in default
    assert len(represented) == 19


def test_all_lots(deck):
    count = joins = 0
    for k, row in deck.items():
        if row["role"] != "Lot":
            continue
        r = row["rules"]
        n = r["cards"]
        payload = get(sr.lot_text(row, 15), "EXACT_CANONICAL_CONTENT_JSON")
        assert [payload["chapter"], payload["portion"]] == list(sr.rules.reward_lines(n))
        assert payload["title"] == r["name"]
        assert all(payload[a] == b for a,b in row["observed"].items())
        d = payload["diagram"]
        assert len(d["slot_labels"]) == n and d["between"] == ["+"] * (n-1)
        assert (k=="l019") == ("MISSING" in row["signs"])
        if k == "l019":
            assert d["slot_labels"][3:5] == ["ADJECTIVE"] * 2
        if k == "l027":
            assert d["captions"] == [dict(span=2, caption="PAIR", positions=[6,7])]
            assert payload["flavor"] == "With brick for stone, they raised a monument to pride."
        if k == "l028":
            assert d["slot_labels"][4:] == ["TITLE"] * 3
            assert payload["verse"].endswith("Deuteronomy 29:29")
        count += n
        joins += len(d["between"])
    assert (count, joins) == (170, 140)


def test_offline_restriction():
    for event in ["socket.connect", "socket.getaddrinfo", "socket.__new__", "os.system",
                  "os.exec", "subprocess.Popen", "os.fork"]:
        with pytest.raises(RuntimeError):
            offline(event, ("python", ["python", "-m", "hypertext.gemini.style"]))


@pytest.mark.parametrize("k", ["w003", "w004", "l019"])
def test_replay_full_gate_and_reject_drift(k, deck, tmp_path, monkeypatch):
    row = deck[k]
    p = tmp_path / "request.json"
    out = tmp_path / "case"
    sr.write(p, sr.json_text(sr.form(k, row, 15)))

    def stop(*args, **kwargs):
        raise AssertionError("attempt to edit, sign, spawn or send")

    monkeypatch.setattr(sr.daily, "_apply_fixed_elements_before_gate", stop)
    monkeypatch.setattr(sr.daily, "phase_revise", stop)
    monkeypatch.setattr(sr.daily, "_parse_revise_form", stop)
    monkeypatch.setattr(socket, "socket", stop)
    popen = subprocess.Popen

    def allowed(cmd, *args, **kwargs):
        if cmd != ["fc-match", "-f", "%{file}", "Liberation Serif"]:
            stop()
        return popen(cmd, *args, **kwargs)

    monkeypatch.setattr(subprocess, "Popen", allowed)
    receipt = sr.proof(out, p)
    assert not any(receipt[t] for t in ("released", "rendered", "model_called"))
    assert sr.digest(out / "card_1024x1536.png") == row["source_sha256"]
    refs = out / "reference-pack.json"
    pack = sr.load(refs)
    assert [r["sha256"] for r in pack["references"]] == [row["source_sha256"], row["template"]]
    damage = {"layout.txt": b"do a rebuild"}
    if k.startswith("w"):
        assert receipt["counts"] == {t:sr.load(out / "card.json")["content"][t] for t in sr.STATS}
        damage.update({"original.json": b"{}", "original.txt": b"altered"})
        for key in sr.load(out / "card.json")["content"]:
            recipe = sr.load(out / "card.json")
            recipe["content"][key] = None
            original = (out / "card.json").read_bytes()
            (out / "card.json").write_text(sr.json_text(recipe))
            with pytest.raises(ValueError, match="recipe differs"):
                sr.check_inputs(row, 15, out)
            (out / "card.json").write_bytes(original)
    damaged = deepcopy(pack)
    damaged["references"].reverse()
    damage["reference-pack.json"] = sr.json_text(damaged).encode()
    damaged = deepcopy(pack)
    damaged["references"][0]["sha256"] = "0"*64
    damage["./reference-pack.json"] = sr.json_text(damaged).encode()
    snap, = (out / "reference-inputs").iterdir()
    damage[str(snap.relative_to(out))] = b"modified pixels"
    for name, replacement in damage.items():
        file = out / name
        original = file.read_bytes()
        file.write_bytes(replacement)
        with pytest.raises(ValueError):
            sr.check_inputs(row, 15, out)
        file.write_bytes(original)
    sr.check_inputs(row, 15, out)
    with pytest.raises(FileExistsError):
        sr.proof(out, p)

