"""Read-only optical measurements for the Hypertext layout review.

No pixel output, approvals or invitations to edit a face. Units are half-open
native image pixels except for the clearly marked reward measurements.
"""
from __future__ import annotations

from collections import Counter
from math import ceil, floor, isfinite
from statistics import median

from .spacing_review import require


def groups(im, rect, cutoff, *, bright=False):
    """8-connected components in a fixed region. No row wrap at either edge."""
    a, b, x1, y1 = rect
    require(0 <= a < x1 <= im.width and 0 <= b < y1 <= im.height, "invalid search box")
    crop = im.crop(rect).convert("L")
    mask = bytearray(crop.point([int(i > cutoff if bright else i < cutoff)
                                 for i in range(256)]).tobytes())
    w, h = crop.size
    for seed in range(len(mask)):
        if not mask[seed]:
            continue
        mask[seed] = 0
        stack = [seed]
        points = []
        while stack:
            p = stack.pop()
            y, x = divmod(p, w)
            points.append((a+x, b+y))
            for iy in range(max(0, y-1), min(h, y+2)):
                for ix in range(max(0, x-1), min(w, x+2)):
                    i = iy*w + ix
                    if mask[i]:
                        mask[i] = 0
                        stack.append(i)
        yield points


def bounds(points):
    require(bool(points), "missing ink")
    x, y = zip(*points)
    return [min(x), min(y), max(x)+1, max(y)+1]


def measure(im, points):
    l, t, r, b = bounds(points)
    # Coverage of a glyph and its horizontal/vertical density profiles.
    w, h = r-l, b-t
    profile = [0]*24
    colors = [[], [], []]
    pixels = im.load()
    for x, y in points:
        profile[16*(x-l)//w] += 1
        profile[16+8*(y-t)//h] += 1
        for values, v in zip(colors, pixels[x,y][:3]):
            values.append(v)
    return dict(box=[l,t,r,b], width=w, height=h, ink=len(points),
                median_rgb=[median(v) for v in colors],
                profile=[round(v/len(points), 6) for v in profile])


def heading(im, mid=669, scale=1.0, cutoff=145):
    """Follow lettering through its middle, excluding detached rails and dust."""
    cx = 518
    w, h = ceil(145*scale), ceil(21*scale)
    parts = groups(im, (cx-w, mid-h, cx+w, mid+h), cutoff)
    text = []
    for p in parts:
        l, t, r, b = bounds(p)
        if t <= mid < b and b-t >= 15*scale:
            text.extend(p)
    z = measure(im, text)
    l, t, r, b = z["box"]
    require(l > cx-w and r < cx+w and t > mid-h and b < mid+h, "clipped heading")
    require(abs((l+r)/2-cx) <= 3 and 120*scale < r-l < 145*scale and
            20*scale < b-t < 30*scale, "heading identity or scale")
    return z


def heading_control(im):
    observed = [heading(im, cutoff=c) for c in (125,135,141,145)]
    for field in ("width", "height"):
        values = [z[field] for z in observed]
        require(max(values)-min(values) <= 2, "unstable heading")
    return observed[-1]


def compare_type(old, new, f, *, tolerance=1.2):
    """Only reject. Stable global weight cannot authenticate a face or a font."""
    require(f in (1.0, 1.15, 1.20), "unexpected factor")
    for field in ("width","height"):
        require(abs(old[field]*f-new[field]) <= tolerance, "letter proportions or gain")
    require(abs(new["ink"]/(old["ink"]*f*f)-1) <= .08, "letter weight")
    require(len(old["median_rgb"]) == len(new["median_rgb"]) == 3 and
            all(abs(a-b) <= 12 for a,b in zip(old["median_rgb"],new["median_rgb"])),
            "letter color")
    require(len(old["profile"]) == len(new["profile"]) == 24 and
            sum(abs(a-b) for a,b in zip(old["profile"],new["profile"])) <= .20,
            "letter structure")


def pluses(im, key, cutoff):
    y = {"l001":850, "l015":850, "l016":840, "l026":840, "l030":840}.get(key,848)
    result = []
    for p in groups(im,(112,y-71,922,y+72),cutoff):
        l,t,r,b = bounds(p)
        w,h = r-l,b-t
        if not (7 <= w <= 29 and 8 <= h <= 30 and .63 <= w/h < 1.5):
            continue
        cols,rows = Counter(x for x,v in p),Counter(v for x,v in p)
        x,y0 = max(cols,key=cols.get),max(rows,key=rows.get)
        if (cols[x] >= .83*h and rows[y0] >= .83*w and
                l+.21*w <= x <= l+.79*w and t+.20*h <= y0 <= t+.8*h):
            result.append([l,t,r,b])
    return sorted(result)


def check_signs(im, key, expected, *, margin):
    """Match each gap once, rather than accepting a total for the whole row."""
    positions = [v for v in expected if v is not None]
    for t in (110,125,140):
        marks = pluses(im,key,t)
        require(len(marks) == len(positions), "missing or extra plus")
        for (l,top,r,bot),target in zip(marks,positions):
            require(abs((l+r)/2-target) <= margin, "misplaced plus")
    return marks


def box(rect):
    a,b,c,d = rect
    require(all(isfinite(v) for v in rect) and a < c and b < d, "bad rectangle")
    return [floor(a),floor(b),ceil(c),ceil(d)]


def samples(im, rect, cutoff=140, *, bright=False):
    return [q for pts in groups(im,box(rect),cutoff,bright=bright) for q in pts]


def shape(im, rect, *, bright=False):
    return measure(im, samples(im,rect,116 if bright else 140,bright=bright))


def shifted(original, new, src, dx, dy, *, label):
    """Measure the full inky outline, not just total fill. Verify rigid movement."""
    a,b,c,d = box(src)
    q = set(samples(original,(a,b,c,d)))
    require(len(q)>10, "no source "+label)
    best = 0
    for x in {floor(dx),ceil(dx)}:
        for y in {floor(dy),ceil(dy)}:
            p = {(u-x,v-y) for u,v in samples(new,(a+x,b+y,c+x,d+y))}
            best = max(best,len(p&q)/len(p|q))
    require(best >= .90, label+" differs")
    return round(best,5)


def layout_spans(item, m):
    """Read group membership independently of the supplied captions."""
    from .spacing_review import rules
    rule = item["rules"]
    require(rule == rules.validate_phase(rule), "Lot identity or rewards")
    rec = rule["recipe"]
    require(len(rule["composition"]) == m["slots"] == rule["cards"], "Lot slots")
    spans = []
    if rec["kind"] == "groups":
        require(len(m["captions"]) == len(rec["groups"]) == len(m["braces"]), "groups")
        i = 0
        for g,cap,brace in zip(rec["groups"],m["captions"],m["braces"]):
            j = i+g["count"]
            require(cap["slots"] == [i+1,j] and cap["text"] == g["caption"], "group identity")
            require((brace is None) == (j-i==1), "brace missing or extra")
            if brace:
                lo,hi = m["fixed_slots"][i][0],m["fixed_slots"][j-1][1]
                require(abs(brace[0]-lo) <= 5 and abs(brace[2]-hi) <= 5, "brace span")
                spans.append([brace,0,0])
            i = j
        require(i==rule["cards"], "group count")
    elif rec["kind"] == "all_types_plus_pair":
        require(m["pair"]["span"] == [6,7] and rule["composition"][-2:] == ["PAIR"]*2,
                "pair positions")
        dx = m["center_x"][5]-m["origin_x"][5]
        require(dx == m["center_x"][6]-m["origin_x"][6], "split pair")
        dy = m["move_y"]
        a,b,c,d = m["pair"]["brace"]
        src = [a-dx,b-dy,c-dx,d-dy]
        require(src == [689,907,905,931], "pair brace")
        spans.append([src,dx,dy])
    else:
        require(rec["kind"] == "fixed" and "braces" not in m and "pair" not in m and
                rule["composition"] == rec["composition"], "fixed recipe")
    return spans


def slots(original, current, item, m, control, *, source):
    """Check all slot caps and feet and every group brace in the ordered positions."""
    spans = layout_spans(item,m)
    checks = []
    for rect,dx,dy in spans:
        checks.append(shifted(original,current,rect,0 if source else dx,0 if source else dy,
                              label="brace"))
    if "fixed_slots" in m:
        # Unlabelled slots are completely fixed, with the captions below them.
        require(len(m["fixed_slots"])==m["slots"], "grouped slots")
        y = min(b[1] for b in m["braces"] if b)
        for l,r in m["fixed_slots"]:
            checks.append(shifted(original,current,(l,777,r,y-1),0,0,label="group slot"))
        return checks
    require(len(control["crowns"]) == len(control["labels"]) == m["slots"], "slot controls")
    dy = m["move_y"]
    for i,(l,r) in enumerate(control["crowns"]):
        dx = m["center_x"][i]-m["origin_x"][i]
        for key,label in (("icon_bounds","icon and corners"),("lower_bounds","foot")):
            a,b = m[key]
            checks.append(shifted(original,current,(l,a-dy,r,b-dy),0 if source else dx,
                                  0 if source else dy,label=label))
    return checks


def labels(original, new, m, control, gain):
    f = (100+gain)/100
    pairs = []
    if "captions" in m:
        pairs.extend((c["source"],c["caption"]) for c in m["captions"])
    else:
        y,h = m["center_y"],m["height"]
        for i,src in enumerate(control["labels"]):
            x,w = m["center_x"][i],m["label_widths"][i]
            rect = [x-w/2,y-h/2,x+w/2,y+h/2]
            if src is None:
                require("pair" in m and i in (5,6) and not samples(new,rect), "pair slot filled")
            else:
                pairs.append((src,rect))
        if "pair" in m:
            pairs.append((m["pair"]["source"],m["pair"]["caption"]))
    for src,rect in pairs:
        a,b,c,d = rect
        actual = shape(new,(a-2,b-2,c+2,d+2))
        compare_type(shape(original,src),actual,f)
        l,t,r,B = actual["box"]
        require(abs(l+r-a-c)<=3 and abs(t+B-b-d)<=3, "label off center")
    return len(pairs)


def word_ink(im, top, bottom):
    """Whole ability only. Include punctuation. Reject dark pixels close to the frame."""
    field = (70,top,966,bottom)
    pixels = im.load()
    pts = []
    for x,y in samples(im,field,135):
        r,g,b = pixels[x,y][:3]
        if r<94 or (r<=156 and r-b<=60):
            pts.append((x,y))
    require(pts,"missing body")
    return pts


def weight(old,new,f):
    require(.91 <= new["ink"]/(old["ink"]*f*f) <= 1.09, "body ink weight or size")
    require(len(old["median_rgb"]) == len(new["median_rgb"]) == 3 and
            all(abs(a-b)<=12 for a,b in zip(old["median_rgb"],new["median_rgb"])),
            "body color")


def check_rows(pts, m, h, head_bottom):
    """Check row extrema and true minimum air, including x shifts of up to four."""
    widths = m["widths"]
    if "baselines" in m:
        mid = [base-h*.29 for base in m["baselines"]]
    else:
        mid = [line["top_y"]+h*.50 for line in m["line_boundaries"]]
    require(len(mid)==len(widths) and all(upper<lower for upper,lower in zip(mid,mid[1:])),
            "body row guides")
    rows = [[] for _ in mid]
    for x,y in pts:
        row = min(range(len(mid)),key=lambda i:abs(y-mid[i]))
        rows[row].append((x,y))
    boxes = []
    prev = {}
    for w,points in zip(widths,rows):
        l,t,r,b = bounds(points)
        require(l>=79 and r<=957 and abs(r-l-w)<=3 and abs(l+r-1036)<=4, "width or alignment")
        if not prev:
            require(t-head_bottom>=5,"heading gap")
        else:
            air = min(y-prev.get(x+i,-1000) for x,y in points for i in range(-4,5))
            require(air>=4, "body spacing")
        boxes.append([l,t,r,b])
        prev = {}
        for x,y in points:
            prev[x] = max(prev.get(x,0),y+1)
    require(boxes[-1][3]<=m["y_bounds"][1]-3, "bottom gap")
    return boxes


def word_return(original, current, key, m, gain):
    f = (100+gain)/100
    old = heading_control(original)
    expected = old["height"]*f
    require(abs(expected-m["grow_heading_to"]) < .0001, "incorrect heading target")
    mid = round(m["heading_top"]+expected/2)
    new = heading(current,mid,f)
    compare_type(old,new,f)
    _,t,_,b = new["box"]
    a,end = m["y_bounds"]
    require(t-a>=3 and abs(t-m["heading_top"])<=1.1, "header clearance")
    old_pts = word_ink(original,old["box"][3]+1,775-(2 if key=="w076" else 0))
    pts = word_ink(current,b+1,end)
    weight(measure(original,old_pts),measure(current,pts),f)
    return check_rows(pts,m,expected,b)


def lot_return(original, current, key, item, m, control, gain):
    marks = check_signs(current,key,m["sign_x"],margin=2.5)
    slots(original,current,item,m,control,source=False)
    if "center_y" in m:
        for i,(a,b,c,d) in enumerate(marks):
            require(abs((b+d)/2-m["center_y"])<=3, "sign height")
            require(abs((c-a)-m["sign_widths"][i])<=2, "sign weight or width")
            l = m["center_x"][i]+m["label_widths"][i]/2
            r = m["center_x"][i+1]-m["label_widths"][i+1]/2
            require(min(a-l,r-c)>=4,"sign crowds label")
    else:
        for (l,r),(a,b,c,d),(L,R) in zip(m["fixed_slots"],marks,m["fixed_slots"][1:]):
            require(r<a<c<L,"group separator position")
    labels(original,current,m,control,gain)
    return marks


def reward(im, span):
    """Measure bright text on the original navy field, in native coordinates."""
    require(span in (507,552,576),"unexpected ribbon field")
    center,half = (375-31)*1024/689,(span/2-5)*1024/689
    window = box((center-half,314,center+half,464))
    # Ignore isolated paper specks. Retain punctuation including the colon.
    pts = [p for comp in groups(im,window,116,bright=True) if len(comp)>=4 for p in comp]
    cols = Counter(y for x,y in pts)
    yy = sorted(cols)
    br = [(a,b) for a,b in zip(yy,yy[1:]) if b-a>6]
    require(len(br)==1,"reward rows missing or merged")
    ceiling,floor_y = br[0]
    upper = [(x,y) for x,y in pts if y<=ceiling]
    lower = [(x,y) for x,y in pts if y>=floor_y]
    xs = sorted(set(x for x,y in upper))
    gaps = sorted(((b-a-1,a,b) for a,b in zip(xs,xs[1:])),reverse=True)[:3]
    require(len(gaps)==3 and min(v[0] for v in gaps)>=8,"reward words touch")
    breaks = sorted(v[2] for v in gaps)
    runs = [measure(im,[(x,y) for x,y in upper if l<=x<r])
            for l,r in zip([xs[0]]+breaks,breaks+[xs[-1]+1])]
    require(min(runs[0]["box"][0]-window[0],window[2]-runs[-1]["box"][2])>=1,
            "ribbon text touches edge")
    return dict(first=runs,second=measure(im,lower),vertical_gap=floor_y-ceiling-1,
                spaces=[v[0] for v in sorted(gaps,key=lambda g:g[1])])


def ribbon_control(im,control):
    row = reward(im,507)
    for z,v in zip(row["first"]+[row["second"]],control["reward_parts"]+[control["portion"]],strict=True):
        target = [(n-o)*d/s for n,o,d,s in zip(v,(31,8,31,8),(1024,1536,1024,1536),(689,1034,689,1034))]
        # First-line parts share a vertical envelope in the original print.
        l,t,r,b = z["box"]
        require(abs(l-target[0])<=3 and abs(r-target[2])<=3 and t>=target[1]-3
                and b<=target[3]+3,"ribbon different from print")
    return row


def reward_return(original, current, m, control, gain):
    ref = ribbon_control(original,control)
    now = reward(current,m["ribbon_trim_px"]["inner_span"])
    for old,new in zip(ref["first"]+[ref["second"]],now["first"]+[now["second"]],strict=True):
        compare_type(old,new,(100+gain)/100,tolerance=2)
    require(abs(now["vertical_gap"]*1034/1536-12)<=1.5 and
            all(abs(g*689/1024-8)<=1.5 for g in now["spaces"]), "ribbon spacing")
    return now
