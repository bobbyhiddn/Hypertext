"""Sensitivity of a fixed header crop to uniform 2K sampling, in memory.

This never builds or outputs an image of a new face. Exact 1024 -> 1664
scaling is 13/8. A 128 px square becomes 208 px. Only the interior is
measured, away from resampling edge support. No simulated lettering.
"""
from pathlib import Path
import csv
import hashlib
import json
from statistics import median
from PIL import Image, ImageChops

out=Path(__file__).resolve().parent
repo=out.with_name("whole-face-01")/"review"
def table():
    cards=json.loads((repo/"operator_review/ppaug-046-offline/edition.json").read_text())["cards"]
    records=[]
    for k,source in cards.items():
        if source["role"]=="back":
            continue
        path=repo/source["source"]
        assert hashlib.sha256(path.read_bytes()).hexdigest()==source["source_sha256"]
        with Image.open(path) as im:
            assert im.size==(1024,1536) and im.mode=="RGB"
            tile=im.crop((0,0,128,128))
        assert tile.tobytes()==tile.copy().tobytes()
        for method in (Image.Resampling.BICUBIC,Image.Resampling.LANCZOS):
            # Exercise just the fixed frame and badge. The return filter is
            # the shared package's Lanczos kernel at precisely its scale.
            test=tile.resize((208,208),method).resize((128,128),Image.Resampling.LANCZOS)
            diff=ImageChops.difference(tile,test).crop((8,8,120,120))
            channels=diff.split()
            maximum=ImageChops.lighter(ImageChops.lighter(channels[0],channels[1]),channels[2])
            hist=maximum.histogram()
            assert sum(hist)==112**2
            records.append(dict(id=k,enlarge=method.name,reduce="LANCZOS",pixels=sum(hist),
                                changed=sum(hist[1:]),maximum=maximum.getextrema()[1]))
    return records

if __name__=="__main__":
    records=table()
    assert len(records)==240
    with (out/"fixed_control.csv").open("w",newline="") as f:
        w=csv.DictWriter(f,fieldnames=records[0])
        w.writeheader()
        w.writerows(records)
    for m in ("BICUBIC","LANCZOS"):
        diffs=[x["changed"] for x in records if x["enlarge"]==m]
        print(m,len(diffs),"fixed crops; exact:",diffs.count(0),"changed pixels (min, median, max):",
              min(diffs),median(diffs),max(diffs),"of",112**2)
