"""Only original whole cards are used. Faults are applied to measurements, not images."""
from copy import deepcopy
from collections import Counter
from pathlib import Path
import pytest
from PIL import Image
from hypertext.pipeline import spacing_precision as p

o = p.optical
sl = p.sl
sr = p.sr


@pytest.fixture(scope="module")
def data():
    index,cards = sl.index()
    return index,cards,p.regions(cards)


def card(cards,k):
    path = sr.verified(sr.ROOT/cards[k]["source"],cards[k]["source_sha256"])
    with Image.open(path) as im:
        return im.convert("RGB")


def test_all_headings_and_guides(data):
    index,cards,regs = data
    changed = Counter()
    adjusted = []
    seen = set()
    for k,c in cards.items():
        if c["role"]!="Word":
            continue
        im = card(cards,k)
        heading = o.heading_control(im)
        assert regs[k]["heading"]==heading["box"]
        o.compare_type(heading,heading,1.0)
        seen.add(k)
        for n in [15,20]:
            before = index[k+"-"+str(n)]["measurements"]
            original = deepcopy(before)
            m = p.corrected(k,c,before,regs[k],heading,n)
            assert before==original
            assert abs(m["grow_heading_to"]-heading["height"]*(100+n)/100)<.0001
            if m["grow_heading_to"]!=before["grow_heading_to"]:
                changed[n]+=1
            if m.get("uncertainty_px"):
                assert m["scope"]=="forecast" and m["closest_rows"]>=4
                adjusted.append((k,n,m["remaining"]))
            with pytest.raises(ValueError):
                o.compare_type(heading,heading,(n+100)/100)
    assert len(seen)==90 and changed=={15:56,20:53}
    assert sorted(adjusted)==[("w006",15,2),("w023",15,5)]


@pytest.mark.parametrize("k",["w003","w004","w006","w023","w052","w059","w076"])
def test_drift(data,k):
    index,cards,regs = data
    im = card(cards,k)
    h = o.heading_control(im)
    faults = [{"height":h["height"]+2},{"width":h["width"]-3},{"ink":h["ink"]*.84},
              {"median_rgb":[255]*3},{"profile":[0]*24},{"ink":h["ink"]*1.13}]
    for damage in faults:
        with pytest.raises(ValueError):
            o.compare_type(h,h|damage,1.0)
    with pytest.raises(ValueError,match="weight"):
        o.weight(h,h|{"ink":h["ink"]*1.1},1.0)
    with pytest.raises(ValueError,match="color"):
        o.weight(h,h|{"median_rgb":[255,255,255]},1.0)
    m = index[k+"-15"]["measurements"]
    with pytest.raises(ValueError,match="heading drift"):
        p.corrected(k,cards[k],m,regs[k]|{"heading":[1,2,3,4]},h,15)
    with pytest.raises(ValueError):
        o.word_return(im,im,k,p.corrected(k,cards[k],m,regs[k],h,15),15)


def test_all_lot_controls(data):
    index,cards,regs = data
    checks = Counter()
    for k,c in cards.items():
        if c["role"]!="Lot":
            continue
        im = card(cards,k)
        expected = [None if x=="MISSING" else int(x) for x in c["signs"].split()]
        marks = o.check_signs(im,k,expected,margin=4)
        checks["signs"]+=len(marks)
        checks["slots"]+=len(expected)+1
        checks["missing"]+=expected.count(None)
        a = o.ribbon_control(im,regs[k])
        checks["reward_lines"]+=2
        assert len(a["first"])==4
        for n in (15,20):
            m = index[k+"-"+str(n)]["measurements"]
            controls = o.slots(im,im,c,m,regs[k],source=True)
            assert controls and min(controls)==1
            if n==15:
                checks["shapes"]+=len(controls)
            with pytest.raises(ValueError):
                o.reward_return(im,im,m,regs[k],n)
            with pytest.raises(ValueError):
                o.lot_return(im,im,k,c,m,regs[k],n)
    assert checks=={"signs":139,"slots":170,"missing":1,"reward_lines":60,"shapes":319}


def test_chorus_and_misplaced_marks(data):
    index,cards,regs = data
    for k in ("l002","l019","l026","l027"):
        im = card(cards,k)
        seq = [None if z=="MISSING" else int(z) for z in cards[k]["signs"].split()]
        if k=="l019":
            assert seq[3] is None
            with pytest.raises(ValueError,match="missing"):
                o.check_signs(im,k,index["l019-15"]["measurements"]["sign_x"],margin=4)
        with pytest.raises(ValueError,match="misplaced"):
            o.check_signs(im,k,seq[::-1],margin=4)
        with pytest.raises(ValueError,match="missing"):
            o.check_signs(im,k,seq[:-1],margin=4)


@pytest.mark.parametrize("k",["l001","l015","l016","l026","l027","l030"])
def test_group_drift(data,k):
    index,cards,regs = data
    m = deepcopy(index[k+"-15"]["measurements"])
    if k=="l027":
        m["pair"]["span"]=[5,6]
    else:
        m["braces"][0][2]-=75
    with pytest.raises(ValueError,match="brace|pair"):
        o.layout_spans(cards[k],m)


def test_wrong_slots_and_rewards(data):
    index,cards,regs = data
    m = index["l002-15"]["measurements"]
    for field,value in [("owner_letters",7),("visitor_letters",0),("composition",["VERB"]*5)]:
        c = deepcopy(cards["l002"])
        c["rules"][field] = value
        with pytest.raises(ValueError):
            o.layout_spans(c,m)
    im = card(cards,"l002")
    bad = deepcopy(regs["l002"])
    bad["crowns"].reverse()
    with pytest.raises(ValueError):
        o.slots(im,card(cards,"l003"),cards["l002"],m,bad,source=True)


@pytest.mark.parametrize("key",["fallback","fallback_model","fallback_used","substituted_font",
                                "edited","layered","stamp","composite","watermarked","fixed_elements"])
def test_indirect_changes(key):
    with pytest.raises(ValueError,match="intervention"):
        p.reject_flags([{},{"output":{"post":[{key:"changed"}]}}])
    p.reject_flags({key:False})


def test_stats_per_position(data):
    _,cards,_ = data
    row = cards["w003"]
    values = sr.load((sr.ROOT/row["source"]).parents[1]/"card.json")["content"]
    stats = {s:values[s] for s in sr.STATS}
    cost = {"passed":True}
    rows = []
    for name,count in stats.items():
        slots = []
        for j in range(5):
            v = "filled" if j<count else "empty"
            slots.append(dict(passed=True,observed_state=v,expected_state=v))
        rows.append(dict(passed=True,name=name,expected_count=count,observed_count=count,slots=slots))
    sample = dict(passed=True,fixed_elements=None,candidate={"sha256":row["source_sha256"]},
                  cost_indicator=cost,rarity_chip=cost,observed_counts=stats,expected_counts=stats,rows=rows)
    receipt = dict(source_sha256=row["source_sha256"],counts=stats)
    assert p.counts(sample,row,receipt)==stats
    for i in range(3):
        for j in range(5):
            bad = deepcopy(sample)
            bad["rows"][i]["slots"][j]["observed_state"] = "partial"
            with pytest.raises(ValueError):
                p.counts(bad,row,receipt)


def test_lot_metadata(data,tmp_path):
    _,cards,_ = data
    row = cards["l019"]
    content = dict(rules=row["rules"],observed=row["observed"],diagram=sr.diagram(row["rules"]))
    meta = dict(recipe=dict(canonical_sha256=sl.sha_text(sr.json_text(content))),
                target=dict(lot_id=19,name="CHORUS",cards=6))
    p.check_identity(meta,row,None,tmp_path)
    for name,value in [("lot_id",18),("name","OTHER"),("cards",5)]:
        m = deepcopy(meta)
        m["target"][name] = value
        with pytest.raises(ValueError):
            p.check_identity(m,row,None,tmp_path)


def test_forecast_gap_type(data):
    index,cards,regs = data
    z = deepcopy(regs["w006"])
    m = index["w006-15"]["measurements"]
    old = o.heading_control(card(cards,"w006"))
    z["trial_15"]["gap_before_gain"][0][0] = 1
    with pytest.raises(ValueError):
        p.corrected("w006",cards["w006"],m,z,old,15)


def test_no_foreign_regions(monkeypatch,data):
    _,cards,_ = data
    monkeypatch.setattr(p,"REGIONS","0"*64)
    with pytest.raises(ValueError):
        p.regions(cards)


def test_registration(data):
    _,cards,_ = data
    im = card(cards,"w006")
    h = o.heading_control(im)
    pts = o.word_ink(im,h["box"][3]+1,775)
    m = dict(widths=[878,878,878],baselines=[712,738,764],y_bounds=[654,769])
    with pytest.raises(ValueError):
        o.check_rows(pts,m,h["height"],h["box"][3])
    m["baselines"]=[700,690,764]
    with pytest.raises(ValueError):
        o.check_rows(pts,m,h["height"],h["box"][3])
