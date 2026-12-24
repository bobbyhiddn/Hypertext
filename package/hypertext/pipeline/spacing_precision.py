"""Offline, versioned lettering and symbol review. No model submission or grading."""
from __future__ import annotations

from pathlib import Path
from copy import deepcopy
from collections import Counter

from PIL import Image

from . import spacing_review as sr, spacing_limits as sl, spacing_optics as optical

VERSION = "hypertext/full-face-measurement/v3"
REGIONS = "e602ff4cabe7e1af2e5b71fa365597ba5c8194467c971b7743f839af1aeda0a6"
require = sr.require


def regions(cards):
    data = sr.load(sr.verified(sr.CONTROL/"regions.json", REGIONS))
    require(len(data)==120 and set(data)=={k for k,v in cards.items() if v["role"]!="back"},
            "missing or extra control")
    for key,item in data.items():
        require(item["source_sha256"]==cards[key]["source_sha256"],"foreign source")
    return data


def counts(gate, item, record):
    require(gate["passed"] is True and gate["fixed_elements"] is None and
            gate["candidate"]["sha256"] == record["source_sha256"] == item["source_sha256"],
            "source gate or stamp")
    require(gate["cost_indicator"]["passed"] and gate["rarity_chip"]["passed"], "cost or rarity")
    recipe = sr.load((sr.ROOT/item["source"]).parents[1]/"card.json")["content"]
    expected = {name:recipe[name] for name in sr.STATS}
    require(gate["expected_counts"]==gate["observed_counts"]==record["counts"]==expected,
            "source stats")
    require([r["name"] for r in gate["rows"]]==list(sr.STATS),"group order")
    for r in gate["rows"]:
        v = expected[r["name"]]
        require(type(v) is int and r["expected_count"]==r["observed_count"]==v and
                r["passed"] and len(r["slots"])==5, "stat group")
        for j,s in enumerate(r["slots"]):
            require(s["passed"] and s["observed_state"]==s["expected_state"]==
                    ("filled" if j<v else "empty"), "stat pattern")
    return expected


def corrected(key, item, m, control, h, gain):
    updated = deepcopy(m)
    require(h["box"]==control["heading"], "heading drift")
    target = round(h["height"]*(100+gain)/100,4)
    # Do not spend a recovered row or move existing lettering closer together.
    require(target <= m["grow_heading_to"]+.0001, "insufficient height allowance")
    updated["grow_heading_to"] = target
    if gain==15 and "trial_15" in control:
        require(key in {"w006","w023"} and m["scope"]=="forecast", "not a forecast")
        trial = control["trial_15"]
        require(set(trial)=={"lines","widths","gap_before_gain","need","remaining",
                "available","closest_rows","y_bounds","heading_top","baselines",
                "vertical_spacing_used","uncertainty_px"}, "unexpected adjustment")
        updated.update(deepcopy(trial))
        gaps = updated["gap_before_gain"]
        require(len(gaps)==len(updated["lines"])==len(updated["widths"])==4 and
                all(len(g)==len(t.split())-1 and all(type(a) is int and 6<=a<=10 for a in g)
                    for g,t in zip(gaps,updated["lines"])), "gap vectors")
    sl.inspect_numbers(key,item,gain,updated)
    return updated


def original(key, item, image, m, control, root):
    if item["role"]=="Word":
        title = optical.heading_control(image)
        require(title["box"]==control["heading"], "wrong header control")
        pts = optical.word_ink(image,title["box"][3]+1,775-2*(key=="w076"))
        stats = counts(sr.load(root/"outputs/source-only.json"),item,sr.load(root/"source-receipt.json"))
        return dict(heading=title,body=optical.measure(image,pts),counts=stats,pips=15)
    expected = [int(s) if s.isdecimal() else None for s in item["signs"].split()]
    require(len(expected)==item["rules"]["cards"]-1 and
            [j for j,x in enumerate(expected) if x is None] == ([3] if key=="l019" else []),
            "unknown missing sign")
    signs = optical.check_signs(image,key,expected,margin=4)
    checks = optical.slots(image,image,item,m,control,source=True)
    require(all(v==1 for v in checks),"control drift")
    return dict(rewards=optical.ribbon_control(image,control),plus=signs,slots=m["slots"],shape_checks=len(checks),
                missing_after=[j+1 for j,x in enumerate(expected) if x is None])


def prepare(src, previous, key, gain, locks, geom):
    tag = f"{key}-{gain}"
    limits,guide,pack = sl.blueprint(src,key,gain,locks)
    sl.check_sidecar(previous/tag,limits,guide)
    item = locks[1][key]
    ctrl = geom[key]
    require(ctrl["source_sha256"]==item["source_sha256"]==limits["source_sha256"],
            "wrong controls")
    original_file = sr.verified(sr.ROOT/item["source"],ctrl["source_sha256"])
    old = limits["measurements"]
    with Image.open(original_file) as im:
        observed = original(key,item,im.convert("RGB"),old,ctrl,src/tag)
    if pack:
        m = corrected(key,item,old,ctrl,observed["heading"],gain)
    else:
        m = deepcopy(old)
    body = guide.splitlines()
    change = "MEASUREMENT_ONLY="
    prior = change+sr.json_text(old)
    require(body.count(prior)==1, "missing prior guide")
    body[body.index(prior)] = change+sr.json_text(m)
    if pack:
        body.insert(-2,"Measure ABILITY on the actual lettering only. Exclude the rule above it. "
                       "A list of gaps on each line gives interword space before enlargement. "
                       "Keep all disputed strokes intact. Check any uncertain cases separately.")
    revised = "\n".join(body)+"\n"
    require(body[-2].startswith("NEGATIVE GRAMMAR: ") and
            all(x in body[-2] for x in sr.DENY), "grammar drift")
    record = dict(limits,contract=VERSION,controls_sha256=REGIONS,
                  previous_guide_sha256=limits["guide_sha256"],guide_sha256=sl.sha_text(revised),
                  observations=observed,measurements=m,original_control=True)
    return record,revised,pack


def export(src, previous, output):
    roots = [Path(p).absolute() for p in (src,previous,output)]
    src,previous,output = roots
    require(all(v==v.resolve() for v in roots) and not output.exists() and
            not any(output.is_relative_to(v) for v in (src,previous,sr.ROOT)), "new sibling only")
    locks = sl.index()
    plans,cards = locks
    controls = regions(cards)
    rows,backs = [],{}
    output.mkdir()
    totals = Counter()
    seen = {}
    for k,c in cards.items():
        if c["role"]=="back":
            backs[k] = {v:sr.digest(sr.verified(sr.ROOT/c[v],c[v+"_sha256"])) for v in ("source","print")}
    require(len(backs)==2,"both backs")
    for tag in sorted(plans):
        k,n = tag.split("-")
        record,guide,_ = prepare(src,previous,k,int(n),locks,controls)
        where = output/tag
        where.mkdir()
        sr.write(where/"limits.json",sr.json_text(record))
        sr.write(where/"guide.txt",guide.rstrip("\n"))
        sl.check_sidecar(where,record,guide)
        observed = record["observations"]
        if k in seen:
            require(observed==seen[k],"source measurements differ between sizes")
        else:
            seen[k] = observed
            if "pips" in observed:
                totals["pips"] += observed["pips"]
                totals["Words"] += 1
            else:
                totals["Lots"] += 1
                totals["signs"] += len(observed["plus"])
                totals["slots"] += observed["slots"]
                totals["shapes"] += observed["shape_checks"]
        m = record["measurements"]
        if m.get("grow_heading_to")!=plans[tag]["measurements"].get("grow_heading_to"):
            totals["corrected_at_"+n]+=1
        rows.append(dict(id=k,gain=int(n),guide_sha256=record["guide_sha256"],
                         limits_sha256=sr.digest(where/"limits.json"),status=record["status"]))
    require(len(rows)==240 and set(seen)==set(controls) and
            [totals[x] for x in ("Words","Lots","pips","slots","signs")]==[90,30,1350,170,139],
            "incomplete controls")
    result = dict(contract=VERSION,plans=rows,totals=dict(totals),backs=backs,
                  candidates=0,model_called=False,approved=False,released=False)
    sr.write(output/"inspection.json",sr.json_text(result))
    return dict(totals)


def check_identity(meta, item, pack, path):
    """Word sources and canonical Lot records have different provenance."""
    if item["role"]=="Word":
        require(pack is not None and pack.fix_mode, "Word references")
        target = {"card_type":pack.target_type,"rarity":pack.target_rarity}
        recipe = path/"card.json"
        require(meta["recipe"]["file_sha256"]==sr.digest(recipe) and
                meta["recipe"]["canonical_sha256"]==sr.daily.canonical_recipe_sha256(sr.load(recipe)),
                "recipe linkage")
    else:
        require(pack is None and item["role"]=="Lot", "wrong role")
        rule = item["rules"]
        target = {"lot_id":rule["id"],"name":rule["name"],"cards":rule["cards"]}
        content = {"rules":rule,"observed":item["observed"],"diagram":sr.diagram(rule)}
        require(meta["recipe"]=={"canonical_sha256":sl.sha_text(sr.json_text(content))},
                "Lot recipe or print wording")
    require(sr.json_text(meta["target"])==sr.json_text(target), "return identity")


def reject_flags(data):
    if isinstance(data,dict):
        for name,v in data.items():
            if name in {"stamp","fixed_elements","composite","fallback","fallback_model",
                        "watermarked","signed","painted_overlay","substituted_font","postprocessed",
                        "fallback_used","edited","layered"}:
                require(v is False or v is None, "forbidden intervention "+name)
            reject_flags(v)
    elif isinstance(data,list):
        for v in data:
            reject_flags(v)


def inspect_return(src, previous, current, returned, key, gain, report):
    """Reject discrepancies in a single complete, unmodified image.

    A successful inspection only writes a hold. It cannot make any file final.
    """
    roots = [Path(p).absolute() for p in (src,previous,current,returned,report)]
    src,previous,current,returned,report = roots
    require(all(p.resolve()==p for p in roots) and not report.exists() and
            not any(report.is_relative_to(p) for p in roots[:-1]+[sr.ROOT]), "new report only")
    locks = sl.index()
    controls = regions(locks[1])
    require(type(key) is str and key in controls and type(gain) is int and gain in (15,20),
            "invalid control")
    record,guide,pack = prepare(src,previous,key,gain,locks,controls)
    tag = f"{key}-{gain}"
    folder = current/tag
    require(folder.resolve()==folder and not any((folder/name).is_symlink()
            for name in ("limits.json","guide.txt")), "linked guide")
    sl.check_sidecar(folder,record,guide)
    require(record["measurements"].get("remaining",0)>=0,"negative space")
    names = ("card_1024x1536.png","generation.json","generation-provenance.json")
    image,gen,prov = files = [returned/name for name in names]
    require(all(p.is_file() and p.resolve()==p for p in files), "missing or linked file")
    require(set(returned.iterdir())==set(files), "only an unstamped return in this folder")
    before = [sr.digest(p) for p in files]
    generation,meta = sr.load(gen),sr.load(prov)
    reject_flags([generation,meta])
    refs = sr.load(src/tag/"reference-pack.json")
    if pack:
        for entry,path in zip(refs["references"],pack.paths,strict=True):
            entry["resolved_path"] = path
    sl.check_lineage(record,generation,meta,before[0],before[1],refs)
    item = locks[1][key]
    check_identity(meta,item,pack,src/tag)
    require(before[0] not in {r["source_sha256"] for r in locks[1].values()},
            "archived file returned as new")
    require(type(generation.get("reference_count")) is int and
            type(meta["settings"].get("reference_count")) is int, "reference count type")
    sr.check_original(image,before[0])
    master = sr.verified(sr.ROOT/item["source"],record["source_sha256"])
    sl.check_pixels(master,image,item["role"])
    m = record["measurements"]
    with Image.open(master) as a, Image.open(image) as b:
        old,new = a.convert("RGB"),b.convert("RGB")
        if pack:
            metrics = {"rows":optical.word_return(old,new,key,m,gain)}
        else:
            metrics = {"signs":optical.lot_return(old,new,key,item,m,controls[key],gain),
                       "rewards":optical.reward_return(old,new,m,controls[key],gain)}
    report.mkdir()
    if pack:
        recipe = src/tag/"card.json"
        (report/"card.json").write_bytes(recipe.read_bytes())
        gate = sr.daily._run_stat_pip_visual_gate(card_dir=report,out_png=image,reference_pack=pack,
                                                 report_name="unstamped.json",stamp=False)
        counts(gate,dict(item,source_sha256=before[0]),
               dict(source_sha256=before[0],counts=record["observations"]["counts"]))
    else:
        # Use post-move positions above. The stock coarse fill check assumes
        # a uniformly spaced row and is insufficient for a relocated diagram.
        require(len(metrics["signs"])==m["slots"]-1, "Lot count")
    require(before==[sr.digest(p) for p in files],"return changed during review")
    sr.verified(master,record["source_sha256"])
    sl.check_sidecar(folder,record,guide)
    hold = dict(id=key,gain=gain,contract=VERSION,guide_sha256=record["guide_sha256"],
                controls_sha256=REGIONS,candidate_sha256=before[0],metadata_sha256=before[1:],
                approved=False,released=False,metrics=metrics,
                pending=["printed content, typography, art and symbols","automated quality",
                         "independent human review","matching book and physical tests"])
    sr.write(report/"hold.json",sr.json_text(hold))
    return hold
