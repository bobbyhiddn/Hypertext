"""Controls use only original files or synthetic metadata. No edited faces."""
from collections import Counter

import pytest

from hypertext.pipeline import spacing_limits as sl


@pytest.fixture(scope="module")
def locks():
    return sl.index()


def test_measurements(locks):
    index, cards = locks
    checks = Counter()
    for tag, row in index.items():
        k, n = tag.split("-")
        z = row["measurements"]
        sl.inspect_numbers(k, cards[k], int(n), z)
        assert cards[k]["role"] != "back"
        assert row["source"] == cards[k]["source_sha256"]
        assert row["template"] == cards[k]["template"]
        checks[n, z["scope"]] += 1
    assert checks == {("15", "intact"): 74, ("20", "intact"): 73, ("20", "short"): 1,
                      ("15", "forecast"): 16, ("20", "forecast"): 16,
                      ("15", "diagram"): 30, ("20", "diagram"): 30}
    assert {t for t, r in index.items() if r["measurements"]["blocked"]} == {
        "w013-20", "w023-20", "l019-15", "l019-20"}


@pytest.mark.parametrize("k,field,value", [
    ("w003", "remaining", 404), ("w003", "lines", ["Different"]),
    ("w003", "widths", [879]), ("w006", "closest_rows", 3),
    ("l001", "captions", []), ("l019", "restore_at_4_5", False),
    ("l019", "sign_x", [1, 2, 3, 4]), ("l019", "sign_x", [100]*5),
    ("l027", "pair", {"span": [5, 6]}), ("l024", "corner_air", 3),
    ("l030", "sign_air", 2)])
def test_drift(locks, k, field, value):
    index, cards = locks
    m = index[k+"-15"]["measurements"] | {field: value}
    with pytest.raises(ValueError):
        sl.inspect_numbers(k, cards[k], 15, m)


def test_no_override(monkeypatch):
    monkeypatch.setenv("GEMINI_IMAGE_MODEL", "legacy")
    with pytest.raises(ValueError, match="fallback"):
        sl.require_model(sl.MODEL)


def test_unchanged_or_foreign_pixels(locks):
    _, cards = locks
    for k, other in [("w003", "w004"), ("l019", "l023")]:
        path = sl.sr.ROOT / cards[k]["source"]
        with pytest.raises(ValueError, match="unchanged"):
            sl.check_pixels(path, path, cards[k]["role"])
        with pytest.raises(ValueError, match="fixed artwork|image format"):
            sl.check_pixels(path, sl.sr.ROOT / cards[other]["source"], cards[k]["role"])


def test_lineage(locks):
    index, _ = locks
    z = index["w003-15"]
    model = sl.MODEL
    guide = sl.sha_text("hypothetical metadata unit test")
    record = dict(model=model, source_sha256=z["source"], template_sha256=z["template"],
                  reference_pack_sha256=z["references"], guide_sha256=guide,
                  measurements=z["measurements"])
    gen = dict(status="success", model=model, width=1024, height=1536,
               mime_type="image/png", attempts=1, reference_count=2, output_sha256="candidate")
    settings = dict(mode="fix", full_card_generation=True, model=model,
                    response_modalities=["IMAGE"], image_size="2K", aspect_ratio="2:3",
                    reference_count=2)
    output = dict(generation_metadata_sha256="meta", gemini_output_sha256="candidate",
                  sha256="candidate")
    refs = dict(mode="fix", references=[dict(position=1, sha256=z["source"]),
                                        dict(position=2, sha256=z["template"])])
    prov = dict(contract="hypertext.full-card-generation-provenance/v1", settings=settings,
                reference_pack=refs, reference_pack_sha256=z["references"],
                prompt=dict(sha256=guide), output=output)
    sl.check_lineage(record, gen, prov, "candidate", "meta", refs)
    for key, value in (("model", "older"), ("model", None), ("fallback", True),
                       ("width", 1014), ("attempts", False), ("reference_count", 1),
                       ("mime_type", "image/jpeg"), ("status", "failure"),
                       ("output_sha256", "repainted")):
        with pytest.raises(ValueError):
            sl.check_lineage(record, gen | {key: value}, prov, "candidate", "meta", refs)
    for key, value in (("mode", "generate"), ("model", "legacy"), ("fallback", True),
                       ("full_card_generation", False), ("response_modalities", ["TEXT"]),
                       ("image_size", "1K"), ("aspect_ratio", "1:1"), ("composite", True),
                       ("fixed_elements", True), ("stamp", True), ("signed", True)):
        with pytest.raises(ValueError):
            sl.check_lineage(record, gen, prov | {"settings": settings | {key: value}},
                             "candidate", "meta", refs)
    for key, value in (("prompt", {"sha256": "other"}), ("reference_pack_sha256", "other"),
                       ("output", output | {"gemini_output_sha256": "before"}),
                       ("reference_pack", refs | {"references": refs["references"][::-1]})):
        with pytest.raises(ValueError):
            sl.check_lineage(record, gen, prov | {key: value}, "candidate", "meta", refs)


def test_sidecar_edits(tmp_path):
    record = {"gain": 15, "candidate": False}
    sl.sr.write(tmp_path / "limits.json", sl.sr.json_text(record))
    sl.sr.write(tmp_path / "guide.txt", "review only")
    sl.check_sidecar(tmp_path, record, "review only\n")
    for data, guide in [(record, "use substitute type\n"), (record | {"gain": 20}, "review only\n")]:
        with pytest.raises(ValueError):
            sl.check_sidecar(tmp_path, data, guide)
