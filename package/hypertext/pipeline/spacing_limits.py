"""REQ-PPAUG-046. Offline measurement sidecars. This module never authorizes a render."""
from __future__ import annotations

from pathlib import Path
import hashlib

from PIL import Image

from hypertext.pipeline import spacing_review as sr
from hypertext.gemini.config import image_model

LOCK = "ebaf545570c5359d9e63c0c3cbfdd1c276ce7a788de8ebb7fb5a4db298c370be"
MODEL = "gemini-nano-banana-3"
CONTRACT = "hypertext/full-face-measurement/v2"
RULES = (
    "One complete 1024 by 1536 face. The illustration, frame, text, ink, weight, "
    "proportions, hierarchy and positions of the fixed elements follow reference 1. "
    "Reference 2 controls the template family. Preserve every original glyph shape, "
    "punctuation mark, capital, bold or italic span and native diacritic. "
    "Never substitute a font, synthesize a glyph, scale a single axis, shrink an exception, "
    "omit copy, change a statistic, add a signature or print any measurement. "
    "No fallback, separate layers, manual repaint, fixed-element stamp or patch. "
    "The numbers below are review limits only. Do not print them."
)
WORD = (
    "Keep horizontal center 518 and maximum width 878 in native pixels. "
    "Keep all three stat groups and all fifteen circles in their original positions. "
    "Leave at least three pixels at each horizontal rule of the ability field, five below "
    "the heading and four between opposing text contours. Keep words together. "
    "Line boundaries use one-based original body lines and exclusive x positions "
    "in the native source. A forecast never permits splitting touching ink. "
    "Use vertical spacing only in the named regions. Preserve the rails and corners."
)
LOT = (
    "Use native diagram coordinates. Keep the icons and their corners together. "
    "Keep every plus sign separate and every caption centered on its own group. "
    "Numbers for untyped slots reserve space only. Never fill these with text or icons. "
    "Ribbon dimensions alone use the 750 by 1050 trim at 300 pixels per inch. "
    "Keep the original outer span of 624, two reward lines with 12 pixels between them, "
    "and eight pixels between adjacent parts of the first line. Match the gold rails, "
    "notches, folds, original lettering and navy fill. Keep the order of both rewards."
)
require = sr.require


def index():
    data = sr.load(sr.verified(sr.CONTROL / "limits.json", LOCK))
    cards = sr.edition()
    expected = {f"{key}-{n}" for key, row in cards.items()
                if row["role"] != "back" for n in (15, 20)}
    require(len(expected) == 240 and set(data) == expected, "incomplete limits")
    return data, cards


def require_model(model):
    require(model == MODEL == sr.DEFAULT_IMAGE_MODEL == image_model(),
            "unexpected image model or fallback")


def inspect_numbers(key, item, gain, m):
    require(type(gain) is int and gain in (15, 20), "gain")
    if item["role"] == "Word":
        require(m["scope"] in ("intact", "short", "forecast"), "unknown measurement")
        require(m["remaining"] == m["available"] - m["need"] and
                m["blocked"] is (m["remaining"] < 0), "budget")
        require(m["center_x"] == 518 and m["max_width"] == 878 and
                all(0 < x <= 878 for x in m["widths"]), "width")
        require(m["closest_rows"] >= 4, "clearance")
        if not m["blocked"]:
            a, b = m["y_bounds"]
            used = m["vertical_spacing_used"]
            require(a >= 630 and b-a == 115 + m["need"] and
                    used.get("languages left", 0) == used.get("languages right", 0) and
                    sum(used.values()) - used.get("languages right", 0) == m["need"],
                    "vertical allocation")
            require(a+3 <= m["heading_top"] + .0001, "heading")
            require(len(m.get("baselines", m.get("line_boundaries", []))) == len(m["widths"]),
                    "line count")
        if "lines" in m:
            original = sr.load((sr.ROOT / item["source"]).parents[1] / "card.json")
            require(" ".join(m["lines"]) == original["content"]["ABILITY_TEXT"], "wording")
    else:
        require(item["role"] == "Lot" and m["scope"] == "diagram", "role")
        n = item["rules"]["cards"]
        require(m["slots"] == n and len(m["sign_x"]) == n-1, "slots or signs")
        require(m["restore_at_4_5"] is m["blocked"] is (key == "l019"), "missing sign")
        r = m["ribbon_trim_px"]
        require(r["inner_span"] == (552 if gain == 15 else 576) and
                r["inner_span"] + 2*r["tail"] == 624 and
                r["tail"] == r["notch"] + r["outline"] + r["rail"] + r["navy"] and
                r["navy"] >= 6 and r["side"] >= 7 and r["height"] <= 84, "ribbon")
        require(m["sign_air"] >= 5, "sign clearance")
        centers = m.get("center_x")
        if centers is None:
            centers = [(a+b)/2 for a, b in m["fixed_slots"]]
        require(len(centers) == n and all(centers[j] < x < centers[j+1]
                for j, x in enumerate(m["sign_x"])), "sign outside adjacent slots")
        if "captions" in m:
            groups = item["rules"]["recipe"]["groups"]
            require([a["text"] for a in m["captions"]] == [g["caption"] for g in groups]
                    and min(a["air"] for a in m["captions"]) >= 6, "group drift")
        else:
            require(m["corner_air"] >= 5 and m["vertical_air"] >= 4 and m["side_air"] >= 10,
                    "crowded slot")
            for j, x in enumerate(m["sign_x"]):
                for i in (j, j+1):
                    space = abs(x-m["center_x"][i]) - (m["label_widths"][i]+m["sign_widths"][j])/2
                    require(space >= m["sign_air"], "plus conflict")
        if key == "l027":
            require(m["pair"]["span"] == [6, 7] and m["pair"]["between"] >= 6 and
                    m["pair"]["below_corners"] >= 4, "pair")


def sha_text(s):
    return hashlib.sha256(s.encode("utf-8")).hexdigest()


def blueprint(src, key, gain, locks=None):
    data, cards = locks or index()
    tag = f"{key}-{gain}"
    require(tag in data and type(gain) is int, "not a front at this size")
    d, item = data[tag], cards[key]
    m = d["measurements"]
    inspect_numbers(key, item, gain, m)
    folder = src / tag
    require(folder.resolve() == folder.absolute(), "source path")
    receipt = sr.load(sr.verified(folder / "source-receipt.json", d["receipt"]))
    require_model(receipt["default_model"])
    require((receipt["id"], receipt["gain"]) == (key, gain), "receipt identity")
    require(all(receipt[t] is False for t in ("released", "rendered", "model_called")),
            "not original inspection")
    require(d["source"] == item["source_sha256"] == receipt["source_sha256"]
            and d["template"] == item["template"], "reference drift")
    require((d["references"], d["layout"]) ==
            (receipt["reference_sha256"], receipt["layout_sha256"]), "source records")
    ticket = sr.verified(src / "requests" / (tag + ".json"), receipt["form_sha256"])
    require(sr.parse(ticket, cards) == (key, item, gain), "wrong source request")
    sr.verified(folder / "reference-pack.json", d["references"])
    sr.verified(folder / "card_1024x1536.png", d["source"])
    layout = sr.verified(folder / "layout.txt", d["layout"]).read_text()
    original, snap, pack = sr.check_inputs(item, gain, folder)
    require(sr.digest(original) == sr.digest(snap) == d["source"], "snapshot drift")
    require((pack is None) == (item["role"] == "Lot"), "wrong group")
    if pack:
        counts = {s: sr.load(folder / "card.json")["content"][s] for s in sr.STATS}
        require(receipt["counts"] == counts and receipt["cost"] and receipt["rarity"],
                "incorrect source stats")
    else:
        require(receipt["expected"] == item["rules"]["cards"]-1 and
                receipt["missing"] is (key == "l019") and receipt["icon_fill"], "Lot gate")
    body = layout.splitlines()
    require(body[-1].startswith("Output only one vertical 1024x1536") and
            body[-2].startswith("NEGATIVE GRAMMAR: "), "grammar changed")
    require(all(v in body[-2] for v in sr.DENY), "missing negative")
    status = []
    if m["scope"] == "forecast":
        status.append("Unresolved source ink. These limits are conditional.")
    if m.get("remaining", 0) < 0:
        status.append("Insufficient space. Reject this line plan at this size.")
    if m.get("restore_at_4_5"):
        status.append("Missing sign on source. Require a separate sign between slots 4 and 5.")
    if item["role"] == "Lot":
        status.append("Original ribbon folds do not clear the lettering. Inspect the new geometry.")
    body[-2:-2] = [RULES, WORD if pack else LOT, "MEASUREMENT_ONLY=" + sr.json_text(m)]
    guide = "\n".join(body) + "\n"
    limits = dict(contract=CONTRACT, id=key, gain=gain, label=item["label"],
                  edition=sr.EDITION_SHA256, lock=LOCK, model=MODEL, no_fallback=True,
                  measurements=m, status=status, source_sha256=d["source"],
                  print_sha256=item["print_sha256"], template_sha256=d["template"],
                  reference_pack_sha256=d["references"], original_layout_sha256=d["layout"],
                  guide_sha256=sha_text(guide), receipt_sha256=d["receipt"],
                  live_request=False, candidate=False, art_approved=False,
                  print_approved=False, released=False)
    return limits, guide, pack


def check_sidecar(folder, record, guide):
    require((folder / "limits.json").read_bytes() == (sr.json_text(record)+"\n").encode(),
            "changed limits")
    require((folder / "guide.txt").read_bytes() == guide.encode(), "changed guide")


def export(src, output):
    src, output = src.absolute(), output.absolute()
    require_model(MODEL)
    require(output.resolve() == output and not output.is_relative_to(sr.ROOT) and
            not output.is_relative_to(src) and not output.exists(), "new evidence only")
    locks = index()
    data, cards = locks
    backs = {}
    for k, row in cards.items():
        if row["role"] == "back":
            backs[k] = {t: sr.digest(sr.verified(sr.ROOT / row[t], row[t+"_sha256"]))
                        for t in ("source", "print")}
    require(len(backs) == 2, "both backs")
    output.mkdir()
    summary = []
    for tag in sorted(data):
        k, n = tag.split("-")
        record, guide, _ = blueprint(src, k, int(n), locks)
        folder = output / tag
        folder.mkdir()
        sr.write(folder / "limits.json", sr.json_text(record))
        sr.write(folder / "guide.txt", guide.removesuffix("\n"))
        check_sidecar(folder, record, guide)
        summary.append({k: record[k] for k in ("id", "label", "gain", "guide_sha256", "status")})
    require(len(summary) == 240, "coverage")
    sr.write(output / "inspection.json", sr.json_text(dict(
        contract=CONTRACT, backs=backs, plans=summary, candidates=0,
        print_approved=False, model_called=False)))
    return summary


def check_lineage(record, generation, provenance, raw_sha, meta_sha, expected_refs):
    """Check one unstamped, whole-image return. No path in metadata is executed or followed."""
    require(record["measurements"].get("remaining", 0) >= 0, "negative space")
    require_model(record["model"])
    require_model(generation.get("model"))
    settings = provenance.get("settings", {})
    require_model(settings.get("model"))
    require(provenance.get("contract") == "hypertext.full-card-generation-provenance/v1",
            "missing full-card record")
    require(generation.get("status") == "success" and
            generation.get("mime_type") == "image/png" and
            (generation.get("width"), generation.get("height")) == (1024, 1536) and
            type(generation.get("attempts")) is int and
            1 <= generation["attempts"] <= sr.image_contract.MAX_ATTEMPTS, "generation")
    require(settings.get("mode") == "fix" and settings.get("full_card_generation") is True
            and settings.get("response_modalities") == ["IMAGE"]
            and settings.get("image_size") == "2K" and settings.get("aspect_ratio") == "2:3"
            and settings.get("reference_count") == generation.get("reference_count") == 2,
            "not a complete original-first request")
    require(not any(a.get(k) for a in (generation, provenance, settings)
                    for k in ("fallback", "fallback_model", "stamp", "fixed_elements",
                              "composite", "watermarked", "signed", "painted_overlay")),
            "fallback or intervention")
    require(provenance["prompt"]["sha256"] == record["guide_sha256"], "wrong guide")
    require(provenance["reference_pack_sha256"] == record["reference_pack_sha256"],
            "reference pack digest")
    refs = provenance["reference_pack"]
    require(refs == expected_refs and refs["mode"] == "fix" and
            [(v["position"], v["sha256"]) for v in refs["references"]] ==
            [(1, record["source_sha256"]), (2, record["template_sha256"])], "reference order")
    output = provenance["output"]
    require(output["generation_metadata_sha256"] == meta_sha, "generation linkage")
    require(output["gemini_output_sha256"] == output["sha256"] ==
            generation["output_sha256"] == raw_sha, "image modified")
    require(raw_sha != record["source_sha256"], "unchanged source")


def check_pixels(original, candidate, role):
    """Reject drift in the fixed fields or an unchanged body. No implied style pass."""
    require(role in ("Word", "Lot"), "not a face")
    word = role == "Word"
    with Image.open(original) as old, Image.open(candidate) as new:
        require(new.format == "PNG" and new.size == old.size == (1024, 1536)
                and new.mode == old.mode and getattr(new, "n_frames", 1) == 1
                and "transparency" not in new.info, "image format")
        a, b = old.convert("RGBA"), new.convert("RGBA")
        require(b.getchannel("A").getextrema() == (255, 255), "transparent image")

        def equal(rect):
            return a.crop(rect).tobytes() == b.crop(rect).tobytes()

        # Preserve the outer frame and header, the entire Word illustration and
        # all stats, and the footer. These strict checks only reject drift.
        foot = 1458 if word else 1464
        for zone in ((0, 0, 1024, 625 if word else 275),
                     (0, foot, 1024, 1536), (0, 0, 35, 1536), (990, 0, 1024, 1536)):
            require(equal(zone), "fixed artwork differs")
        fields = [(75, 655, 959, 769)] if word else [(126, 321, 904, 463), (100, 750, 930, 1075)]
        require(all(not equal(rect) for rect in fields), "unchanged reading field")


def inspect_return(src, packet, returned, key, gain, report):
    """Offline rejection screen. A surviving image must still undergo every other review."""
    limits, guide, pack = blueprint(src, key, gain)
    tag = f"{key}-{gain}"
    check_sidecar(packet / tag, limits, guide)
    require(report.resolve() == report.absolute() and not report.exists()
            and all(not report.is_relative_to(root) for root in (src, packet, returned, sr.ROOT)),
            "separate report")
    candidate = returned / "card_1024x1536.png"
    gen, prov = returned / "generation.json", returned / "generation-provenance.json"
    for p in (candidate, gen, prov):
        require(p.resolve() == p.absolute() and p.is_file(), "real files only")
    require(not (returned / "fixed-elements.json").exists(), "stamp not allowed")
    blob = sr.digest(candidate)
    lineage = sr.load(prov)
    meta = sr.digest(gen)
    refs = sr.load(src / tag / "reference-pack.json")
    if pack:
        for item, resolved in zip(refs["references"], pack.paths):
            item["resolved_path"] = resolved
    check_lineage(limits, sr.load(gen), lineage, blob, meta, refs)
    item = sr.edition()[key]
    source = sr.verified(sr.ROOT / item["source"], limits["source_sha256"])
    sr.check_original(candidate, blob)
    check_pixels(source, candidate, item["role"])
    if pack:
        recipe = src / tag / "card.json"
        require(lineage["recipe"]["file_sha256"] == sr.digest(recipe) and
                lineage["recipe"]["canonical_sha256"] ==
                sr.daily.canonical_recipe_sha256(sr.load(recipe)), "recipe drift")
        require(lineage["target"] == dict(card_type=pack.target_type, rarity=pack.target_rarity),
                "identity drift")
        report.mkdir()
        (report / "card.json").write_bytes(recipe.read_bytes())
        gate = sr.daily._run_stat_pip_visual_gate(
            card_dir=report, out_png=candidate, reference_pack=pack,
            report_name="unstamped.json", stamp=False)
        require(gate["passed"] and gate["fixed_elements"] is None and
                gate["candidate"]["sha256"] == blob, "Word gate")
    else:
        # The stock Lot repair script lacks this verified full-face input contract.
        # Do not promote an icon-fill or a missing sign check into a Lot acceptance.
        raise ValueError("Lot requires an audited complete-face return and symbol verification")
    sr.verified(candidate, blob)
    sr.verified(gen, meta)
    sr.write(report / "hold.json", sr.json_text(dict(
        contract=CONTRACT, candidate_sha256=blob, approved=False, released=False,
        pending=["lettering and style", "exact text, icons and ornament", "geometry and gain",
                 "automated quality", "human visual review", "matched edition and physical tests"])))
