"""Bounded review of a full-image spacing request. Offline files only.

No input text field can request a rewrite. No production commands import this
module. The evidence is for the unchanged source, never a newly generated card.
"""
from __future__ import annotations

from copy import deepcopy
import hashlib
import json
from pathlib import Path

from hypertext.cards import validate
from hypertext.cards import visual_descriptors as vd
from hypertext.gemini import image_contract
from hypertext.gemini.config import DEFAULT_IMAGE_MODEL
from hypertext.gemini.reference_pack import ReferencePack
from hypertext.lots import rules
from hypertext.pipeline import daily

EDITION_SHA256 = "b1ee42fab9cf86b643f14e3a6683cd5ac9078eff99b2bcdc3a18d332a25d0dde"
ROOT = Path(__file__).resolve().parents[3]
CONTROL = ROOT / "operator_review/ppaug-046-offline"
SERIES = ROOT / "series/2026-Q1"
SCHEMA = ROOT / "schema/hypertext_card.schema.json"
STATS = ("STAT_LORE", "STAT_CONTEXT", "STAT_COMPLEXITY")
TITLE_WARNING = "TITLE cards should have WILD_ID set"
FORM = "hypertext/spacing-measurement/v1"
SCOPE = "Offline source inspection only. No render, signature or release."
DENY = ("no logos", "no new badges or motifs", "no pseudo-writing", "no fantasy HUD",
        "no new terms, captions, labels, statistics or game mechanics",
        "no modern UI", "no new flourishes or decorative motifs", "no extra copy",
        "no change of typeface, color, weight, proportions, alignment or emphasis",
        "no altered art, retouching, painted-over patches, layers or composite parts",
        "no deleted, condensed, substituted, stretched or squeezed glyphs")


def require(ok, reason):
    if not ok:
        raise ValueError(reason)


def digest(p):
    return hashlib.sha256(p.read_bytes()).hexdigest()


def json_text(data):
    return json.dumps(data, ensure_ascii=False, sort_keys=True, separators=(",", ":"),
                      allow_nan=False)


def unique(pairs):
    d = {}
    for key, v in pairs:
        require(key not in d, "duplicate key " + key)
        d[key] = v
    return d


def load(p):
    return json.loads(p.read_text(encoding="utf-8"), object_pairs_hook=unique)


def write(p, content):
    with p.open("x", encoding="utf-8") as f:
        f.write(content + "\n")


def verified(p, expected):
    require(p.resolve() == p.absolute() and digest(p) == expected, "source drift: " + str(p))
    return p


def edition():
    # The exact checked-in edition is the trust anchor, never a proposal's own metadata.
    path = verified(CONTROL / "edition.json", EDITION_SHA256)
    lock = load(path)
    for name, sha in lock["protected"].items():
        verified(ROOT / name, sha)
    require(len(lock["cards"]) == 122, "incomplete edition")
    return lock["cards"]


def form(key, item, gain):
    require(item["role"] in ("Word", "Lot"), "keep both backs unchanged")
    require(type(gain) is int and gain in (15, 20), "unsupported scale")
    return dict(contract=FORM, card=key, gain_percent=gain, source=item["source_sha256"],
                edition=EDITION_SHA256, mode="fix", operation="layout-only")


def parse(path, cards):
    require(path.is_file() and not path.is_symlink() and path.stat().st_size < 1024, "form")
    ticket = load(path)
    require(type(ticket) is dict and type(ticket.get("card")) is str, "card id")
    k = ticket["card"]
    require(k in cards, "unknown card")
    item = cards[k]
    require(ticket == form(k, item, ticket.get("gain_percent")), "unexpected edit")
    return k, item, ticket["gain_percent"]


def recipe(row):
    folder = (ROOT / row["source"]).parents[1]
    source = verified(folder / "card.json", row["recipe"])
    historical = verified(folder / "prompt.txt", row["stored_prompt"])
    original = load(source)
    card = deepcopy(original)
    if row["metadata_test"]:
        require(card["style_guide"]["game_name"] == "Hypertext: Towerfall", "unexpected metadata")
        card["style_guide"]["game_name"] = "Hypertext"
        require(daily.build_prompt_text(original) == daily.build_prompt_text(card),
                "game metadata changes serialization")
    require(original["content"] == card["content"], "recipe changed")
    require(SCHEMA.is_file() and not validate.validate_schema(card, load(SCHEMA)), "schema")
    errors, warnings = validate.lint_card(card)
    require(not errors and warnings == ([TITLE_WARNING] if row["title_warning"] else []),
            f"unexpected diagnostics {errors} {warnings}")
    c = card["content"]
    require(c["WORD"] == row["label"] and (c["CARD_TYPE"] == "TITLE") == row["title_warning"],
            "identity")
    require(all(type(c[t]) is int and 1 <= c[t] <= 5 for t in STATS), "pip range")
    require(all(c[f"{t}_VERSE_REF"] in c[f"{t}_VERSE_LINE"] and
                c[f"{t}_VERSE_SNIPPET"] in c[f"{t}_VERSE_LINE"] for t in ("OT", "NT")),
            "verse mismatch")
    return card, source, historical


def descriptor():
    d = vd.load_descriptors()
    global_style = d["HYPERTEXT_GLOBAL"]
    constraints = global_style["negative"]
    i = constraints.index("no filled stat pips")
    constraints[i] = "no stat fill beyond the exact supplied filled count in any group"
    constraints.extend(DENY)
    global_style["aesthetic"].append(
        "premium biblical reference artifact, architectural frame, antique gold, parchment, "
        "navy, restrained ornament and the original serif lettering of reference 1")
    vd.validate_descriptors(d)
    return d


def brief(gain, description):
    return (
        "Reference 1 is the exact face to preserve. Reference 2 is the verified blank template "
        "for frame and placement. Preserve the illustration in reference 1 exactly. "
        "Never use an art description to reinterpret it. Produce one complete face in one image. "
        "Match all original marks, captions, punctuation, costs, symbols, colors, lettering, "
        "line weights, centered text, italics, bold spans, native scripts and hierarchy. "
        "Keep the frame, header, art aperture, pip locations and footer fixed. "
        f"Increase measured ink height AND width of {description} by {gain}% relative to reference 1. "
        "Use only spacing and line breaks between complete words. Separate overlapping lines. "
        "Retain all other text at its original scale. Preserve whitespace at the gold rules. "
        "Do not move or cover art. No placeholders, substitutions, omissions or smaller exceptions."
    )


def pip_instruction(c):
    plan = {name.removeprefix("STAT_"): ["filled"] * c[name] + ["empty"] * (5 - c[name])
            for name in STATS}
    return (
        "Draw exactly fifteen circles in the three labeled groups of five at the template "
        "coordinates. Read the following groups in LORE, CONTEXT, COMPLEXITY order, each from "
        "left to right. Filled means a solid navy disc. Empty means a thin navy outline with "
        "a parchment interior. No gradients, highlights or partial fills. Print no numerals "
        "in this row. Complete all circles in this image. " + json_text(plan)
    )


def replace_bound(lines, old, new):
    require(lines.count(old) == 1, "serializer contract drift")
    lines[lines.index(old)] = new


def word_text(card, gain, observed):
    # Ask the canonical serializer to validate every inherited section. Its legacy
    # image-only defaults must match exactly before substituting the two whole-face lines.
    c = vd.canonical_prompt_content(card["content"])
    d = descriptor()
    pip = pip_instruction(c)
    d["structures"]["WORD_CARD"]["stat_pips"] = pip
    lines = vd.serialize_word_card_prompt(card_type=c["CARD_TYPE"], rarity=c["RARITY_TEXT"],
                                          content=c, mode="EXPLICIT", descriptor=d).splitlines()
    key = "EXACT_CANONICAL_CONTENT_JSON="
    replace_bound(lines, key + json_text(vd.prompt_content_for_image(c)), key + json_text(c))
    replace_bound(lines, "STAT PIPS: paint all fifteen stat pips EMPTY - thin navy outline, "
                  "plain parchment interior - exactly as on the template; never fill any pip. "
                  "The stat values are set after rendering by the deterministic fixed-elements "
                  "stamp, not by you.", "STAT PIPS: " + pip)
    replace_bound(lines, "Copy every JSON value exactly; do not translate, normalize, paraphrase, "
                  "add, omit, or correct text.",
                  "Copy canonical print strings exactly, without rewriting or correction. "
                  "Use the supplied treatments for type, rarity, cost and pips. ART_PROMPT "
                  "is archival metadata only. Preserve the exact picture, light and colors in "
                  "reference 1 even where the archival description differs.")
    lines.insert(-2, brief(gain, "the ABILITY heading and full ability body"))
    if observed:
        lines.insert(-2, "Visual identity check for reference 1, never print this note. " + observed)
    text = "\n".join(lines)
    require(all(p not in text.lower() for p in (
        "no filled stat pips", "all left empty", "never fill", "after rendering",
        "fixed-elements", "all fifteen stat pips empty", "deterministic stamp")), "pip conflict")
    return text


def diagram(rule):
    n = rule["cards"]
    r = rule["recipe"]
    if r["kind"] == "fixed":
        labels = r["composition"]
        groups = []
    elif r["kind"] == "groups":
        labels = [None] * n
        groups = [{"span": g["count"], "caption": g["caption"]} for g in r["groups"]]
    else:
        require(rule["id"] == 27 and r["kind"] == "all_types_plus_pair", "unknown diagram")
        labels = rule["composition"][:5] + [None, None]
        groups = [dict(span=2, caption="PAIR", positions=[6, 7])]
    return dict(slot_labels=labels, captions=groups, between=["+"] * (n-1))


def lot_text(row, gain):
    r = row["rules"]
    n = r["cards"]
    require(rules.validate_phase(r) == r, "Lot rule drift")
    # Verify against the inherited size schema. The legacy page_letters and
    # opponent_letters data are aliases for owner only. They are never printed.
    d = descriptor()
    vd.serialize_lot_prompt(content=r, mode="EXPLICIT", descriptor=d)
    size = d["sizes"][f"LOT_{n}"]
    require(size["page_letters"] == r["owner_letters"], "historical owner alias")
    chapter, portion = rules.reward_lines(n)
    negate = d["HYPERTEXT_GLOBAL"]["negative"]
    whole = dict(upper_left="LOT", upper_right=["CARD COUNT", r["card_count_label"]],
                 title=r["name"], chapter=chapter, portion=portion,
                 context_heading="CONTEXT", **row["observed"],
                 diagram=diagram(r), footer="SERIES: 2026-Q1 Lots")
    order = ["header", "title", "flavor", "chapter", "portion", "verse", "diagram",
             "context_heading", "context", "footer"]
    # v002 visible order comes from the reviewed face. Do not introduce the old ART panel.
    return "\n".join((
        "HYPERTEXT VISUAL DESCRIPTOR v2 / Lot face v002",
        "COMPOSITION=EXPLICIT",
        "GLOBAL=" + json_text(d["HYPERTEXT_GLOBAL"]),
        "FRAME=" + json_text(d["structures"]["LOT"]["geometry"]),
        "SIZE=" + json_text({k: v for k, v in size.items() if k not in ("page_letters", "phase_ids")}),
        "CONTENT_ORDER=" + json_text(order),
        "EXACT_CANONICAL_CONTENT_JSON=" + json_text(whole),
        brief(gain, "both reward lines and diagram labels, including group captions"),
        "Keep Chapter points above Portion letters, visitor before owner. Keep the navy ribbon, "
        "gold edges, symmetrical folded tails, corner ornaments, braces and group spans. "
        "Widen the central writing area within the existing ribbon outline. Keep two lines. "
        "Top line upright and bold, lower line italic. Keep every mark in the same style. "
        "Preserve only the graphical slot corners. No literal brackets around words. "
        f"Keep {n} separate slots and {n-1} visible plus signs in order, one between every pair "
        "of neighboring slots. A null label means an untyped blank slot. Keep shared captions "
        "under their exact groups. Typed slots show the original icon above the exact label. "
        "Never abbreviate or print field names. Never invent art or a Wreath reward.",
        ("Restore the missing plus between slots 4 and 5. Keep both ADJECTIVE slots and icons."
         if r["id"] == 19 else "Retain every separator."),
        "NEGATIVE GRAMMAR: " + "; ".join(negate) + ".",
        "Output only one vertical 1024x1536 Lot Card.",
    ))


def check_original(path, sha):
    verified(path, sha)
    data = path.read_bytes()
    normalized, dimensions = image_contract.decode_and_validate(data, "image/png")
    require(data == normalized and dimensions == (1024, 1536), "source would require resampling")


def lot_pack(snapshot, row):
    n = row["rules"]["cards"]
    entry, = (t for t in load(rules.LOT_TEMPLATE_ROOT / "manifest.json")["templates"]
              if t["cards"] == n)
    template = rules.subtype_reference(n)
    require(entry["sha256"] == row["template"] and ROOT / entry["path"] == template,
            "Lot template drift")
    require(entry["slot_row"]["plus_signs"] == n-1 and entry["slot_row"]["slots"] == n,
            "template slot count")
    check_original(template, row["template"])
    return {"mode": "fix", "contract": "review-only-lot-v002", "references": [
        dict(position=1, role="current_card", path=str(snapshot), sha256=row["source_sha256"]),
        dict(position=2, role="template", path=str(template), sha256=row["template"])]}


def check_inputs(row, gain, folder):
    original = verified(ROOT / row["source"], row["source_sha256"])
    verified(ROOT / row["print"], row["print_sha256"])
    prompt = folder / "layout.txt"
    refs = folder / "reference-pack.json"
    snapshot = folder / "reference-inputs" / f"current-{row['source_sha256']}.png"
    verified(snapshot, row["source_sha256"])
    if row["role"] == "Word":
        card, recipe_file, historical = recipe(row)
        require(load(folder / "card.json") == card, "recipe differs")
        require(digest(folder / "original.json") == digest(recipe_file), "archival recipe differs")
        require(digest(folder / "original.txt") == digest(historical), "archival prompt differs")
        expected = word_text(card, gain, row["art_observation"])
        pack = ReferencePack.read(refs, verify_files=True)
        require(pack.fix_mode and not pack.examples and len(pack.references) == 2, "reference count")
        require(Path(pack.paths[0]) == snapshot and pack.references[0].sha256 == row["source_sha256"]
                and pack.template.sha256 == row["template"], "fix references changed")
        require((pack.target_type, pack.target_rarity) ==
                (card["content"]["CARD_TYPE"], card["content"]["RARITY_TEXT"]), "wrong cell")
    else:
        require(load(refs) == lot_pack(snapshot, row), "Lot reference drift")
        expected = lot_text(row, gain)
        pack = None
    require(prompt.read_bytes() == (expected + "\n").encode("utf-8"), "layout drift")
    return original, snapshot, pack


def proof(folder, ticket):
    """Inspect only exact existing originals in a fresh offline directory."""
    cards = edition()
    key, row, gain = parse(ticket, cards)
    require(not folder.resolve().is_relative_to(ROOT) and folder.resolve() == folder.absolute(),
            "review output must be separate from the checkout")
    folder.mkdir(parents=True, exist_ok=False)
    original = ROOT / row["source"]
    check_original(original, row["source_sha256"])
    image_contract.validate_request("2:3", "2K")
    local = folder / "card_1024x1536.png"
    local.write_bytes(original.read_bytes())
    refs = folder / "reference-pack.json"
    if row["role"] == "Word":
        card, source, historical = recipe(row)
        (folder / "original.json").write_bytes(source.read_bytes())
        (folder / "original.txt").write_bytes(historical.read_bytes())
        write(folder / "card.json", json_text(card))
        text = word_text(card, gain, row["art_observation"])
        c = card["content"]
        built = daily._build_style_refs(
            SERIES, current_card_path=local, fix_mode=True, target_type=c["CARD_TYPE"],
            target_rarity=c["RARITY_TEXT"], target_recipe=card, target_prompt=text)
        built.write(refs)
    else:
        text = lot_text(row, gain)
        snapshot = folder / "reference-inputs" / f"current-{row['source_sha256']}.png"
        snapshot.parent.mkdir()
        snapshot.write_bytes(local.read_bytes())
        write(refs, json_text(lot_pack(snapshot, row)))
    write(folder / "layout.txt", text)
    original, snapshot, pack = check_inputs(row, gain, folder)
    before = {path: digest(path) for path in folder.rglob("*") if path.is_file()}
    result = dict(id=key, gain=gain, label=row["label"], scope=SCOPE, released=False,
                  model_called=False, default_model=DEFAULT_IMAGE_MODEL, rendered=False,
                  reference_sha256=digest(refs), layout_sha256=digest(folder / "layout.txt"),
                  source_sha256=digest(snapshot), form_sha256=digest(ticket))
    check_original(local, row["source_sha256"])
    if pack:
        gate = daily._run_stat_pip_visual_gate(card_dir=folder, out_png=local,
                   reference_pack=pack, report_name="source-only.json", stamp=False)
        counts = {t: c[t] for t in STATS}
        require(gate["passed"] and gate["fixed_elements"] is None and
                gate["candidate"]["sha256"] == row["source_sha256"] and
                gate["cost_indicator"]["passed"] and gate["rarity_chip"]["passed"] and
                gate["expected_counts"] == counts == gate["observed_counts"], "source gate")
        require(tuple(r["name"] for r in gate["rows"]) == STATS, "stat order")
        for r in gate["rows"]:
            require(len(r["slots"]) == 5 and all(s["passed"] and s["observed_state"] ==
                    ("filled" if j < counts[r["name"]] else "empty")
                    for j, s in enumerate(r["slots"])), "pip pattern")
        result.update(counts=counts, original_schema_ok=not row["metadata_test"],
                      title_warning=row["title_warning"], cost=True, rarity=True)
    else:
        from lot_gates import check_icons
        require(not check_icons(local, row["rules"]["composition"]), "coarse icon check")
        result.update(signs=row["signs"], expected=row["rules"]["cards"]-1,
                      missing="MISSING" in row["signs"], icon_fill=True)
    for path, sha in before.items():
        verified(path, sha)
    require(not (folder / "outputs/fixed-elements.json").exists(), "unexpected stamp")
    require(parse(ticket, cards) == (key, row, gain), "changed request")
    check_inputs(row, gain, folder)
    write(folder / "source-receipt.json", json_text(result))
    return result

