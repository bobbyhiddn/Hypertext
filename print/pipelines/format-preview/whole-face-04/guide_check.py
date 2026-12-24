"""Run the frozen checks with all scratch and report outputs redirected."""
from pathlib import Path
import hashlib
import sys
import json
import shutil
import tempfile

out=Path(__file__).resolve().parent
prior=out.with_name("whole-face-03")
sys.path.insert(0,str(prior))
import verify_edition as v

def check():
    assert v.OUT==prior and v.out==prior/"run-03"
    with tempfile.TemporaryDirectory(dir=out/"tmp") as name:
        scratch=Path(name)
        for f in ("regions.json","heading-probe.json"):
            shutil.copyfile(prior/f,scratch/f)
        v.OUT=scratch
        v.compare()
        proof=scratch/"guide-match.json"
        assert proof.read_bytes()==(prior/proof.name).read_bytes()
        page=json.loads(proof.read_text())
        assert page["loaded_box"]==page["printed_reading"]==page["uncoached_chapter"]==None
        assert not page["matched_final_edition"] and page["new_faces"]==0
        assert page["panels"]==32 and page["findings"]==29
        assert page["guide"]==hashlib.sha256((v.guide/"Hypertext-The-Folding-Guide.pdf").read_bytes()).hexdigest()
        shutil.copyfile(proof,out/proof.name)
    print("Identical original-edition book checks and source crops. Physical tests open.")

if __name__=="__main__":
    check()
