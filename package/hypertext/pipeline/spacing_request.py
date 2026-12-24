"""Bounded full-face rehearsal. No transport, API client, signing or repair.

Reconstruct v3 from trusted sources before deriving the only text and image
parts in the request. A frozen measurement file is never itself a prompt.
"""
from __future__ import annotations

import base64
import hashlib
import io
import json
from copy import deepcopy
from pathlib import Path
from tempfile import TemporaryDirectory
import subprocess

from PIL import Image

from . import spacing_review as sr, spacing_limits as sl, spacing_precision as sp

require, dump = sr.require, sr.json_text
VERSION = "hypertext/whole-face-offline/v1"
PILOTS = ("w003", "w004", "l019", "w006", "w023", "l027")
CARD = "EXACT_CANONICAL_CONTENT_JSON"
WORD_ORDER = ["HEADER", "ART", "STATS", "ABILITY", "OT_VERSE", "NT_VERSE",
              "ORIGINAL_LANGUAGES", "TRIVIA", "FOOTER"]
LOT_ORDER = ["header", "title", "flavor", "chapter", "portion", "verse",
             "diagram", "context_heading", "context", "footer"]
COMMON = (
    "Make one complete portrait face. Reference 1 alone sets the exact lettering, "
    "composition, colors, emphasis, ornament and every fixed position. Reference 2 "
    "verifies the template family and frame only. Keep the outer rails, corners, "
    "header and footer pixel identical to reference 1. Keep every word, symbol, "
    "diacritic, capital, punctuation mark, weight, italic and bold span. Keep the "
    "original alignment and hierarchy. All other type stays at its original size. "
    "Copy every print string verbatim. Do not translate, repeat, paraphrase or correct. "
    "Spacing and line breaks may change only as specified. Never separate touching ink. "
    "Do not print field names, coordinates, placeholders or instructions. "
    "No fallback, individual layers, fixed-element stamp, manual repair or signature."
)
WORD = (
    "Keep the entire illustration, header, collector number, type, rarity, cost, "
    "pill, icon, stat labels and every circle at their exact source coordinates. "
    "Preserve the picture pixel for pixel. Render NUMBER after #, with all digits. "
    "Follow TYPE and RARITY for the header treatments. Preserve the original "
    "OT verse then NT verse. Keep Hebrew/Aramaic left and Greek right. Use the "
    "original headings, native scripts, bare italic transliterations and supplied "
    "reference lines with their labels exactly once. Keep trivia in order. Print "
    "SERIES: followed by the supplied SERIES value. Keep all text centered where "
    "centered in reference 1. Only take space from named vertical gaps. "
    "Keep whole words together, centered on x=518 within 878 pixels. Allow at "
    "least three pixels at rules, five below ABILITY, four between opposing row "
    "contours. Source line numbers start at one. Right edges are exclusive. "
    "Word gaps refer to values before enlargement. Use actual ink, excluding rules."
)
LOT = (
    "Retain the LOT badge and exact card count. Keep the title, italic subtitle, "
    "ribbon, verse, diagram, CONTEXT heading, context and footer in that order. "
    "Keep Chapter points above Portion letters, visitor before owner. First reward "
    "upright and bold, second italic. Widen the central writing area, preserving "
    "the original navy ribbon, gold edges and symmetrical folded tails. The ribbon "
    "alone uses 750 by 1050 trim pixels at 300 ppi. Outer width 624. Leave 12 "
    "pixels between the lines and eight between adjacent parts of the first line. "
    "Move the indicated slots, icons, corners, braces and separators together "
    "with their associated fields. Use the original icon above each typed label. "
    "Null labels mean blank untyped slots. Do not fill them. Center shared captions "
    "under their specified groups. Preserve ornamental corners. No literal brackets "
    "or added panels. No illustrations, stat circles or other rewards."
)


def sha(data):
    return hashlib.sha256(data).hexdigest()


def field(guide, name):
    prefix = name + "="
    hits = [s[len(prefix):] for s in guide.splitlines() if s.startswith(prefix)]
    require(len(hits) == 1, "missing or repeated " + name)
    return json.loads(hits[0], object_pairs_hook=sr.unique)


def line(name, data):
    return name + "=" + dump(data)


def _word(item, content, guide, record):
    master = sr.load((sr.ROOT / item["source"]).parents[1] / "card.json")
    expected = sr.vd.canonical_prompt_content(master["content"])
    require(dump(content) == dump(expected) and content["NUMBER"] == record["id"][1:]
            and content["WORD"] == record["label"], "Word identity or content")
    require(field(guide, "CONTENT_ORDER") == WORD_ORDER, "Word order")
    for prefix in ("OT", "NT"):
        label = prefix + " Refs:"
        text = content[prefix + "_REFS"]
        require(text.startswith(label) and text.count(label) == 1, "citation label")
    pip = sr.pip_instruction(content)
    structure = field(guide, "STRUCTURE")
    require(structure["stat_pips"] == pip and guide.splitlines().count("STAT PIPS: " + pip) == 1,
            "ambiguous pips")
    states = json.loads(pip[pip.index("{"):])
    visible = dict(content)
    # Bind the archived description by digest outside the model text. On four
    # faces the archived description and accepted painting visibly diverge.
    visible.pop("ART_PROMPT")
    rows = []
    for stat in sr.STATS:
        n = content[stat]
        name = stat.removeprefix("STAT_")
        require(type(n) is int and n == record["observations"]["counts"][stat]
                and states[name] == ["filled"]*n + ["empty"]*(5-n), "stat mismatch")
        rows.append([name, states[name]])
    kind, rarity = field(guide, "TYPE"), field(guide, "RARITY")
    require(kind["name"] == visible["CARD_TYPE"] and rarity["name"] ==
            visible["RARITY_ICON"] == visible["RARITY_TEXT"], "type or rarity")
    framing = {k: structure[k] for k in ("kind", "geometry", "header")}
    # Never recompute an accepted painting's aperture from a generic fraction.
    framing["geometry"].pop("art_panel_height_fraction")
    framing["geometry"]["art_panel"] = "exact bounds and pixels of reference 1"
    return [
        line("STRUCTURE", framing),
        line("TYPE", kind), line("RARITY", rarity), line("CONTENT_ORDER", WORD_ORDER),
        line(CARD, visible), WORD,
        "STAT PIPS: Draw exactly three groups of five, left to right in the order "
        "below. Filled is solid navy. Empty is a thin navy ring with a parchment "
        "interior. Do not print the counts as numerals. Complete all fifteen now.",
        line("PIP_ROWS", rows),
    ]


def _lot(item, content, guide, record):
    rule = sr.rules.validate_phase(item["rules"])
    n = rule["cards"]
    size = field(guide, "SIZE")
    require(dump(rule) == dump(item["rules"]) and size["card_count"] == n
            and size["chapter_points"] == rule["chapter_value"] and
            rule["id"] == int(record["id"][1:]), "Lot identity")
    require(field(guide, "CONTENT_ORDER") == LOT_ORDER, "Lot order")
    ch, pt = sr.rules.reward_lines(n)
    require(ch == f"CHAPTER VALUE: {rule['chapter_value']} POINTS" and
            pt == f"PORTION VALUE: {rule['visitor_letters']}/{rule['owner_letters']} LETTERS",
            "reward order")
    exact = dict(upper_left="LOT", upper_right=["CARD COUNT", f"{n}-CARD"],
                 title=rule["name"], chapter=ch, portion=pt, **item["observed"],
                 diagram=sr.diagram(rule), context_heading="CONTEXT", footer="SERIES: 2026-Q1 Lots")
    require(dump(content) == dump(exact), "Lot copy, rewards or diagram")
    missing = record["observations"]["missing_after"]
    require(missing == ([4] if rule["id"] == 19 else []), "unknown separator loss")
    extra = []
    if missing:
        require(exact["diagram"]["slot_labels"][3:5] == ["ADJECTIVE"]*2, "CHORUS recipe")
        extra.append("Restore the missing plus between slots 4 and 5. Preserve both ADJECTIVEs.")
    if rule["recipe"]["kind"] == "all_types_plus_pair":
        extra.append("Keep slots 6 and 7 blank with one brace and one PAIR caption below them.")
    sp.optical.layout_spans(item, record["measurements"])
    return [line("FRAME", field(guide, "FRAME")), line("SIZE", size),
            line("CONTENT_ORDER", LOT_ORDER), line(CARD, exact), LOT,
            f"Keep {n} distinct slots with exactly {n-1} separate plus signs. "
            "Place one in every gap between adjacent slots."] + extra


def wrap(item, record, guide, labels):
    """Only the verified v3 fields are projected. No generic fix wrapper."""
    require(sl.sha_text(guide) == record["guide_sha256"], "changed guide")
    style = field(guide, "GLOBAL")
    require(dump(style) == dump(sr.descriptor()["HYPERTEXT_GLOBAL"]), "visual grammar")
    negatives = "NEGATIVE GRAMMAR: " + "; ".join(style["negative"]) + "."
    require(guide.splitlines()[-2] == negatives and all(v in negatives for v in sr.DENY),
            "negative grammar")
    m = deepcopy(record["measurements"])
    require(field(guide, "MEASUREMENT_ONLY") == m, "measurement mismatch")
    require(m.get("remaining", 0) >= 0, "negative space")
    content = field(guide, CARD)
    word = item["role"] == "Word"
    if word:
        fields = _word(item, content, guide, record)
        target = "the ABILITY heading and all its body text"
    else:
        fields = _lot(item, content, guide, record)
        target = "both reward lines and every diagram label including group captions"
    # Keep assessment flags out of rendering instructions. CHORUS is a
    # repair rehearsal only. A deficit never yields a renderable body.
    for k in ("scope", "blocked", "restore_at_4_5", "available", "remaining", "need",
              "uncertainty_px", "closest_rows"):
        m.pop(k, None)
    lines = ["HYPERTEXT VISUAL DESCRIPTOR v2 / FULL FACE FIX v1", *labels, COMMON,
             line("GLOBAL", {k: style[k] for k in ("canvas", "aesthetic")}), *fields,
             f"Enlarge the original glyphs of {target} by {record['gain']}% in both "
             "dimensions relative to reference 1. Use only the original lettering. "
             "Keep every character. Never substitute a font, squeeze a line, shrink an exception or add art. "
             "Use native 1024 by 1536 coordinates unless explicitly marked as trim.",
             line("SPACING", m), negatives, guide.splitlines()[-1]]
    text = "\n".join(lines)
    forbidden = ("all fifteen stat pips empty", "never fill any pip", "no filled stat pips",
                 "fixed-elements", "after rendering", "maintain exact positioning of all",
                 "generate a new", "legacy refs", "revision instructions", "art_prompt",
                 "style verification", "opponent_letters", "page_letters", "page value:",
                 "additional example", "see reference", "style matching:", "placeholder verse")
    require(not any(k in text.lower() for k in forbidden), "contradictory instruction")
    require(text.count("NEGATIVE GRAMMAR: ") == 1 and text.count(CARD+"=") == 1
            and text.count("PIP_ROWS=") == int(word), "duplicate or missing instructions")
    return text


def _identity(folder, item, pack):
    if pack:
        card = sr.load(folder / "card.json")
        recipe = dict(file_sha256=sr.digest(folder / "card.json"),
                      canonical_sha256=sr.daily.canonical_recipe_sha256(card))
        target = dict(card_type=pack.target_type, rarity=pack.target_rarity)
        archive = dict(file_sha256=item["recipe"], prompt_sha256=item["stored_prompt"],
                       canonical_sha256=sr.daily.canonical_recipe_sha256(sr.load(folder/"original.json")),
                       metadata_test=item["metadata_test"], title_warning=item["title_warning"],
                       art_observation=item["art_observation"])
    else:
        rule = item["rules"]
        source = dict(rules=rule, observed=item["observed"], diagram=sr.diagram(rule))
        recipe = dict(canonical_sha256=sl.sha_text(dump(source)))
        target = dict(lot_id=rule["id"], name=rule["name"], cards=rule["cards"])
        archive = dict(printed_copy_sha256=sl.sha_text(dump(item["observed"])),
                       old_manifest_matches=item["old_manifest_matches"])
    identity = dict(target=target, recipe=recipe)
    sp.check_identity(identity, item, pack, folder)
    return dict(identity, archive=archive)


def _references(folder, item, pack):
    refs = sr.load(folder / "reference-pack.json")
    if pack:
        require(pack.root == sr.ROOT and pack.fix_mode and not pack.examples
                and pack.max_examples == sr.daily.MAX_EXAMPLE_REFERENCES
                and dump(pack.to_dict()) == dump(refs), "unexpected Word pack")
        require(pack.template.template_manifest_status == "operator-accepted-canonical",
                "unapproved template")
        for ref, path in zip(refs["references"], pack.paths, strict=True):
            ref["resolved_path"] = path
        labels = [v.gemini_label for v in pack.references]
        template = sr.daily.resolve_template_record(pack.target_type, pack.target_rarity)
        template_path = Path(template["path"])
        require(template["sha256"] == item["template"], "wrong template cell")
    else:
        n = item["rules"]["cards"]
        template_path = sr.rules.subtype_reference(n)
        labels = ["[1] = CURRENT_CARD: original Lot to preserve except for the specified changes",
                  f"[2] = TEMPLATE: verified {n}-card Lot v002 frame reference"]
    current = folder / "reference-inputs" / f"current-{item['source_sha256']}.png"
    parts, media = [], []
    for pos, (entry, label, role, path, digest) in enumerate(zip(
            refs["references"], labels, ("current_card", "template"), (current, template_path),
            (item["source_sha256"], item["template"]), strict=True), 1):
        actual = entry["resolved_path"] if pack else entry["path"]
        require((entry["position"], entry["role"], actual, entry["sha256"]) ==
                (pos, role, str(path), digest), "arbitrary or reordered reference")
        data = sr.verified(path, digest).read_bytes()
        require(sha(data) == digest, "changed input")
        expected = (848, 1264) if pack and pos == 2 else (1024, 1536)
        with Image.open(io.BytesIO(data)) as im:
            require(im.format == "PNG" and im.size == expected and im.n_frames == 1,
                    "reference MIME or dimensions")
            im.verify()
        media.append(dict(position=pos, role=role, sha256=digest, width=expected[0],
                          height=expected[1], mime_type="image/png", bytes=len(data), label=label))
        parts.extend([{"text": "IMAGE " + label},
                      {"inlineData": {"mimeType": "image/png",
                                      "data": base64.b64encode(data).decode("ascii")}}])
    return refs, media, labels, parts


def _rerank(folder, pack, text, scratch):
    """Run the supported selector on an isolated exact copy, never on the archive.

    Only the temporary snapshot's pathname can differ. In this edition the
    curated manifest has no eligible example. Never silently drop a new one.
    """
    with TemporaryDirectory(dir=scratch) as tmp:
        copy = Path(tmp) / "card_1024x1536.png"
        copy.write_bytes((folder / copy.name).read_bytes())
        trial = sr.daily._build_style_refs(
            sr.SERIES, current_card_path=copy, target_type=pack.target_type, fix_mode=True,
            target_rarity=pack.target_rarity, target_recipe=sr.load(folder / "card.json"),
            target_prompt=text)
        require(sr.digest(Path(trial.paths[0])) == pack.references[0].sha256, "rank source")
        expected = trial.to_dict()
        expected["references"][0]["path"] = pack.references[0].path
        require(dump(expected) == dump(pack.to_dict()), "reference selection drift")


def encode_body(parts, text):
    sr.image_contract.validate_request("2:3", "2K")
    data = {"contents": [{"role": "user", "parts": parts + [{"text": text}]}],
            "generationConfig": {"responseModalities": ["IMAGE"],
                                 "imageConfig": {"aspectRatio": "2:3", "imageSize": "2K"}}}
    return dump(data).encode("utf-8")


def valid_body(raw, media, text):
    """Independently re-open the final serialized object, including wrappers."""
    parsed = json.loads(raw, object_pairs_hook=sr.unique)
    require(set(parsed) == {"contents", "generationConfig"} and parsed["generationConfig"] ==
            {"responseModalities": ["IMAGE"], "imageConfig": {"imageSize": "2K", "aspectRatio": "2:3"}},
            "request settings")
    require(len(parsed["contents"]) == 1 and set(parsed["contents"][0]) == {"role", "parts"}
            and parsed["contents"][0]["role"] == "user", "extra wrapper")
    parts = parsed["contents"][0]["parts"]
    require(len(media) == 2 and len(parts) == 5 and parts[-1] == {"text": text}, "altered prompt")
    for i, m in enumerate(media):
        require(parts[i*2] == {"text": "IMAGE " + m["label"]}, "image label or order")
        part = parts[i*2+1]
        require(set(part) == {"inlineData"} and set(part["inlineData"]) == {"mimeType", "data"},
                "unexpected image part")
        image = part["inlineData"]
        blob = base64.b64decode(image["data"], validate=True)
        require(image["mimeType"] == "image/png" and len(blob) == m["bytes"]
                and sha(blob) == m["sha256"], "image identity")


def plain(path):
    require(path.resolve() == path and not path.is_symlink(), "linked or relative path")
    return path


def fresh(output, inputs):
    output = plain(Path(output).absolute())
    require(output.parent.is_dir() and not output.exists()
            and all(not output.is_relative_to(p) for p in (*inputs, sr.ROOT)),
            "new isolated output only")
    return output


def metric_font():
    # Used solely by the existing optically measured rarity gate.
    font = Path(subprocess.run(["fc-match", "-f", "%{file}", "Liberation Serif"],
                               capture_output=True, text=True, check=True).stdout.strip())
    sr.verified(font, "9caef765d2e891c10dd73658894f01e660fe0c1c83e0bda7d6edf561d8f623d4")
    return font


def _source_checks(item, folder, pack, record, scratch):
    """Independently remeasure the source, without writing to its directory."""
    source = sr.verified(sr.ROOT / item["source"], item["source_sha256"])
    if pack:
        metric_font()
        with TemporaryDirectory(dir=scratch) as tmp:
            root = Path(tmp)
            (root/"card.json").write_bytes((folder/"card.json").read_bytes())
            probe = root/"card_1024x1536.png"
            probe.write_bytes(source.read_bytes())
            gate = sr.daily._run_stat_pip_visual_gate(
                card_dir=root, out_png=probe, reference_pack=pack,
                report_name="source.json", stamp=False)
            sr.verified(probe, item["source_sha256"])
            counts = sp.counts(gate, item, sr.load(folder/"source-receipt.json"))
            require(counts == record["observations"]["counts"] and
                    not (root/"outputs/fixed-elements.json").exists(), "source controls differ")
        checks = dict(counts=counts, pips=15, cost=True, rarity=True, stamp=False)
    else:
        from lot_gates import check_icons
        require(not check_icons(source,item["rules"]["composition"]), "source Lot icon band")
        obs = record["observations"]
        checks = dict(slots=obs["slots"], signs=len(obs["plus"]), missing=obs["missing_after"],
                      outlines=obs["shape_checks"], icon_band=True, reward_lines=2)
    sr.verified(source, item["source_sha256"])
    return checks


class Edition:
    def __init__(self, src, previous, current):
        self.roots = tuple(plain(Path(p).absolute()) for p in (src, previous, current))
        self.locks = sl.index()
        self.cards = self.locks[1]
        self.geom = sp.regions(self.cards)
        self.backs = {
            k: {part: sr.digest(sr.verified(sr.ROOT / c[part], c[part + "_sha256"]))
                for part in ("source", "print")}
            for k, c in self.cards.items() if c["role"] == "back"}
        require(set(self.backs) == {"w000", "l000"}, "backs")

    def build(self, key, gain, scratch):
        require(type(key) is str and key in self.geom and type(gain) is int and gain in (15,20),
                "not a front at this gain")
        sl.require_model(sl.MODEL)
        src, prev, cur = self.roots
        tag = f"{key}-{gain}"
        for root in (prev, cur):
            for name in ("limits.json", "guide.txt"):
                require(plain(root / tag / name).is_file(), "missing guide")
        record, guide, pack = sp.prepare(src, prev, key, gain, self.locks, self.geom)
        sl.check_sidecar(cur / tag, record, guide)
        item, folder = self.cards[key], src / tag
        if pack:
            for name in ("card.json", "original.json", "original.txt", "outputs/source-only.json"):
                plain(folder / name)
            expected, _, _ = sr.recipe(item)
            require((folder / "card.json").read_bytes() == (dump(expected)+"\n").encode(),
                    "review recipe bytes")
        refs, media, labels, parts = _references(folder, item, pack)
        facts = {k: record[k] for k in (
            "id", "label", "gain", "edition", "controls_sha256", "lock", "source_sha256",
            "print_sha256", "template_sha256", "guide_sha256", "reference_pack_sha256",
            "receipt_sha256", "status", "model")}
        facts.update(_identity(folder, item, pack))
        facts["original_checks"] = _source_checks(item, folder, pack, record, scratch)
        facts.update(contract=VERSION, reference_count=2, media=media,
                     v3_limits_sha256=sr.digest(cur/tag/"limits.json"),
                     canonical_content_sha256=sl.sha_text(dump(field(guide, CARD))),
                     mode="fix", role=item["role"], approved=False, model_called=False,
                     live_request=False, no_fallback=True, released=False, original_control=True)
        m = record["measurements"]
        require(m["blocked"] is (m.get("remaining", 0)<0 or key == "l019"), "block status")
        facts["decision"] = "deficit" if m.get("remaining", 0) < 0 else "rehearsal-only"
        if facts["decision"] == "deficit":
            return facts, None, refs
        text = wrap(item, record, guide, labels)
        if pack:
            _rerank(folder, pack, text, scratch)
        body = encode_body(parts, text)
        valid_body(body, media, text)
        facts.update(prompt_sha256=sl.sha_text(text), body_sha256=sha(body), body_bytes=len(body))
        return facts, body, refs

    def verify(self, folder, key, gain, scratch):
        """No trust in any caller-supplied filename, hash, instruction or setting."""
        facts, raw, refs = self.build(key, gain, scratch)
        plain(folder)
        names = {"request.json"} if raw is None else {"request.json", "body.json"}
        require({p.name for p in folder.iterdir()} == names, "unexpected request files")
        require(plain(folder/"request.json").read_bytes() == (dump(facts)+"\n").encode(),
                "request identity")
        if raw is not None:
            require(plain(folder/"body.json").read_bytes() == raw, "wrong final payload")
        return facts, refs


def export(edition, output, *, pilots=False):
    output = fresh(output, edition.roots)
    output.mkdir()
    keys = list(PILOTS)
    if not pilots:
        keys += sorted(set(edition.geom) - set(PILOTS))
    index = []
    for gain in (15,20):
        for key in keys:
            tag = f"{key}-{gain}"
            facts, body, _ = edition.build(key, gain, output)
            folder = output / tag
            folder.mkdir()
            sr.write(folder/"request.json", dump(facts))
            if body is not None:
                with (folder/"body.json").open("xb") as f:
                    f.write(body)
                sr.verified(folder/"body.json", facts["body_sha256"])
            index.append(dict(tag=tag, decision=facts["decision"],
                              request_sha256=sr.digest(folder/"request.json")))
    require(len(index) == (12 if pilots else 240), "coverage")
    summary = dict(contract=VERSION, requests=index, backs=edition.backs,
                   approved=False, model_called=False, new_faces=0)
    sr.write(output/"index.json", dump(summary))
    return summary
